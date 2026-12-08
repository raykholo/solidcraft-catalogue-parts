// Stand-in host for a generator's generator.rhai until SolidCraft ships generator.parse (docs/formats/generator.md, section 5):
// the real Rhai engine with SolidCraft's generator function set (engine() below), the documented sandbox limits and the three registered functions
//   table(name, key[, column])   one row (map) / cell (text) of tables/<name>.csv by first-column key; unknown key -> ()
//   refuse(kind, message)        stop with a refusal
//   code_template(fields)        the printed code: asks `python3 runtime/fieldtemplate.py print` (the template printer stand-in)
// usage: rhai-run <generator dir> <function> ['<json argument>' ...]   or   rhai-run --compile <script>...   (no argument on the command line: one JSON argument is read from stdin)
// prints {"ok": true, "value": ...} or {"ok": false, "reason": "invalid" | "not_modelled" | ..., "message": ...} (reason script_error for a script fault)
// Shared by every generator's harness (MISUMI HFS, HIWIN MG). Limits as SolidCraft's generator engine (Limits::generator()): operations
// 100_000, call levels 16, expression depth 32 (functions 16), string 4096 bytes, array 1024, map 256, variables 256, no modules, strict
// variables, source 32 KiB, output 16 KiB, 10_000 host calls, and 100 ms of run time. SolidCraft counts wall time; here the
// process's own CPU time is counted instead, so a busy build machine does not stop a script that SolidCraft would finish, and
// the code_template stand-in (a child process; native in SolidCraft) is not counted. Table cells are typed: whole numbers, decimals, else text.
use rhai::{packages::*, serde::{from_dynamic, to_dynamic}, Dynamic, Engine, EvalAltResult, Map, Position, Scope, FLOAT, INT};
use std::{cell::Cell, collections::HashMap, io::Read, path::Path, process::Command, rc::Rc, time::Duration};

const SOURCE_BYTES: usize = 32 * 1024;
const OUTPUT_BYTES: usize = 16 * 1024;
const HOST_CALLS: u64 = 10_000;
const RUN_TIME: Duration = Duration::from_millis(100);

fn cpu_time() -> Duration {   // user + system CPU time of this process (children excluded)
    let mut u: libc::rusage = unsafe { std::mem::zeroed() };
    unsafe { libc::getrusage(libc::RUSAGE_SELF, &mut u) };
    let t = |v: libc::timeval| Duration::from_secs(v.tv_sec as u64) + Duration::from_micros(v.tv_usec as u64);
    t(u.ru_utime) + t(u.ru_stime)
}

type Tables = Rc<HashMap<String, Vec<(String, Map)>>>;

fn cell(v: &str) -> Dynamic {
    if let Ok(i) = v.parse::<i64>() { return i.into(); }
    if let Ok(f) = v.parse::<f64>() { return f.into(); }
    v.to_string().into()
}

fn load_tables(dir: &Path) -> HashMap<String, Vec<(String, Map)>> {
    let mut out = HashMap::new();
    if let Ok(rd) = std::fs::read_dir(dir.join("tables")) {
        for e in rd.flatten() {
            let p = e.path();
            if p.extension().and_then(|x| x.to_str()) != Some("csv") { continue; }
            let name = p.file_stem().unwrap().to_string_lossy().to_string();
            let mut rdr = csv::Reader::from_path(&p).expect("csv");
            let head: Vec<String> = rdr.headers().unwrap().iter().map(String::from).collect();
            let mut rows = vec![];
            for rec in rdr.records().flatten() {
                let mut m = Map::new();
                for (h, v) in head.iter().zip(rec.iter()) { m.insert(h.as_str().into(), cell(v)); }
                rows.push((rec.get(0).unwrap_or("").to_string(), m));
            }
            out.insert(name, rows);
        }
    }
    out
}

fn find(t: &Tables, name: &str, key: &str) -> Option<Map> {
    t.get(name)?.iter().find(|(k, _)| k == key).map(|(_, m)| m.clone())
}

fn fail(reason: &str, message: String) -> ! {
    println!("{}", serde_json::json!({"ok": false, "reason": reason, "message": message}));
    std::process::exit(0)
}

/// The function set of SolidCraft's generator engine: Engine::new_raw() with only these Rhai packages, and its own
/// arithmetic and maths. No BasicMath package: no trigonometry, exp, ln, log, pow or float `**` (SolidCraft registers
/// those only with a deterministic maths implementation, which the generator runtime does not give). A script that
/// calls one fails here as it does in SolidCraft, with no function found.
fn engine() -> Engine {
    let mut e = Engine::new_raw();
    for m in [LanguageCorePackage::new().as_shared_module(), LogicPackage::new().as_shared_module(),
              BitFieldPackage::new().as_shared_module(), BasicStringPackage::new().as_shared_module(),
              MoreStringPackage::new().as_shared_module(), BasicIteratorPackage::new().as_shared_module(),
              BasicFnPackage::new().as_shared_module(), BasicArrayPackage::new().as_shared_module(),
              BasicMapPackage::new().as_shared_module()] {
        e.register_global_module(m);
    }
    // Registered operators are looked up before the built-in ones, so float `**` can be refused as SolidCraft does.
    e.set_fast_operators(false);
    fn no_float_pow(sig: &str) -> Box<EvalAltResult> { EvalAltResult::ErrorFunctionNotFound(format!("** ({sig})"), Position::NONE).into() }
    e.register_fn("**", |_: FLOAT, _: FLOAT| -> Result<FLOAT, Box<EvalAltResult>> { Err(no_float_pow("f64, f64")) });
    e.register_fn("**", |_: FLOAT, _: INT| -> Result<FLOAT, Box<EvalAltResult>> { Err(no_float_pow("f64, i64")) });
    e.register_fn("**", |_: INT, _: FLOAT| -> Result<FLOAT, Box<EvalAltResult>> { Err(no_float_pow("i64, f64")) });
    e.register_fn("-", |x: FLOAT| -x);
    e.register_fn("-", |x: INT| -> Result<INT, Box<EvalAltResult>> {
        x.checked_neg().ok_or_else(|| EvalAltResult::ErrorArithmetic(format!("integer overflow: -{x}"), Position::NONE).into())
    });
    e.register_fn("+", |x: FLOAT| x);
    e.register_fn("+", |x: INT| x);
    e.register_fn("PI", || std::f64::consts::PI);
    e.register_fn("E", || std::f64::consts::E);
    e.register_fn("sqrt", |x: FLOAT| x.sqrt());
    e.register_fn("floor", |x: FLOAT| x.floor());
    e.register_fn("ceil", |x: FLOAT| x.ceil());
    e.register_fn("ceiling", |x: FLOAT| x.ceil());
    e.register_fn("round", |x: FLOAT| x.round());
    e.register_fn("int", |x: FLOAT| x.trunc());
    e.register_fn("fraction", |x: FLOAT| x.fract());
    e.register_fn("to_int", |x: FLOAT| -> Result<INT, Box<EvalAltResult>> {
        if x.is_finite() && x >= INT::MIN as FLOAT && x <= INT::MAX as FLOAT { Ok(x.trunc() as INT) }
        else { Err(EvalAltResult::ErrorArithmetic(format!("integer overflow: to_int({x})"), Position::NONE).into()) }
    });
    e.register_fn("to_int", |x: INT| x);
    e.register_fn("to_float", |x: INT| x as FLOAT);
    e.register_fn("to_float", |x: FLOAT| x);
    e.register_fn("abs", |x: FLOAT| x.abs());
    e.register_fn("abs", |x: INT| x.abs());
    e.register_fn("sign", |x: FLOAT| -> INT { if x > 0.0 { 1 } else if x < 0.0 { -1 } else { 0 } });
    e.register_fn("sign", |x: INT| x.signum());
    e.register_fn("min", |a: INT, b: INT| a.min(b));
    e.register_fn("max", |a: INT, b: INT| a.max(b));
    e.register_fn("min", |a: FLOAT, b: FLOAT| a.min(b));
    e.register_fn("max", |a: FLOAT, b: FLOAT| a.max(b));
    e.register_fn("min", |a: INT, b: FLOAT| (a as FLOAT).min(b));
    e.register_fn("max", |a: INT, b: FLOAT| (a as FLOAT).max(b));
    e.register_fn("min", |a: FLOAT, b: INT| a.min(b as FLOAT));
    e.register_fn("max", |a: FLOAT, b: INT| a.max(b as FLOAT));
    e.register_fn("is_nan", |x: FLOAT| x.is_nan());
    e.register_fn("is_finite", |x: FLOAT| x.is_finite());
    e.register_fn("is_infinite", |x: FLOAT| x.is_infinite());
    e.register_fn("is_zero", |x: FLOAT| x == 0.0);
    e.register_fn("is_zero", |x: INT| x == 0);
    e.register_fn("is_odd", |x: INT| x % 2 != 0);
    e.register_fn("is_even", |x: INT| x % 2 == 0);
    e.register_fn("parse_int", |s: &str| -> Result<INT, Box<EvalAltResult>> {
        s.trim().parse::<INT>().map_err(|err| EvalAltResult::ErrorArithmetic(format!("Error parsing integer number '{s}': {err}"), Position::NONE).into())
    });
    e.register_fn("parse_float", |s: &str| -> Result<FLOAT, Box<EvalAltResult>> {
        s.trim().parse::<FLOAT>().map_err(|err| EvalAltResult::ErrorArithmetic(format!("Error parsing floating-point number '{s}': {err}"), Position::NONE).into())
    });
    e
}

/// SolidCraft's generator script limits that apply when a script compiles.
fn limits(engine: &mut Engine) {
    engine.set_max_operations(100_000);
    engine.set_max_call_levels(16);
    engine.set_max_expr_depths(32, 16);
    engine.set_max_string_size(4096);
    engine.set_max_array_size(1024);
    engine.set_max_map_size(256);
    engine.set_max_variables(256);
    engine.set_max_modules(0);
    engine.set_strict_variables(true);
    engine.disable_symbol("eval");
}

/// `rhai-run --compile <script>...`: compile each script as SolidCraft's generator engine does and print
/// `ok <script>` or `FAIL <script>: <error>`; exit 1 if any fails. Rhai stops at the first error in a script.
fn compile_only(paths: &[String]) -> ! {
    let mut engine = engine();
    limits(&mut engine);
    let mut bad = 0;
    for path in paths {
        let src = match std::fs::read_to_string(path) { Ok(s) => s, Err(e) => { bad += 1; println!("FAIL {path}: {e}"); continue; } };
        let result = if src.len() > SOURCE_BYTES { Err(format!("{} bytes; the limit is {SOURCE_BYTES}", src.len())) }
                     else { engine.compile(&src).map(|_| ()).map_err(|e| e.to_string()) };
        match result {
            Ok(()) => println!("ok {path}"),
            Err(e) => { bad += 1; println!("FAIL {path}: {e}"); }
        }
    }
    std::process::exit(if bad > 0 { 1 } else { 0 })
}

fn main() {
    let a: Vec<String> = std::env::args().collect();
    if a.get(1).map(String::as_str) == Some("--compile") { compile_only(&a[2..]); }
    let dir = Path::new(&a[1]).to_path_buf();
    let func = a.get(2).map(String::as_str).unwrap_or("resolve").to_string();
    let json_args: Vec<String> = if a.len() > 3 { a[3..].to_vec() } else {
        let mut input = String::new();
        std::io::stdin().read_to_string(&mut input).unwrap();
        vec![input]
    };
    let tables: Tables = Rc::new(load_tables(&dir));
    let mut engine = engine();
    limits(&mut engine);
    engine.set_module_resolver(rhai::module_resolvers::DummyModuleResolver::new());
    let calls = Rc::new(Cell::new(0u64));
    let start = cpu_time();
    { let c = calls.clone();
      engine.on_progress(move |_| {
          if c.get() > HOST_CALLS { return Some(Dynamic::from(format!("more than {HOST_CALLS} host calls"))); }
          if cpu_time().saturating_sub(start) > RUN_TIME { return Some(Dynamic::from(format!("ran longer than {} ms", RUN_TIME.as_millis()))); }
          None
      }); }
    let t1 = tables.clone();
    let c_t1 = calls.clone();
    engine.register_fn("table", move |name: &str, key: &str| -> Dynamic {
        c_t1.set(c_t1.get() + 1);
        find(&t1, name, key).map(Dynamic::from_map).unwrap_or(Dynamic::UNIT)
    });
    let t2 = tables.clone();
    let c_t2 = calls.clone();
    engine.register_fn("table", move |name: &str, key: &str, col: &str| -> Dynamic {
        c_t2.set(c_t2.get() + 1);
        find(&t2, name, key).and_then(|m| m.get(col).cloned()).unwrap_or(Dynamic::UNIT)
    });
    let t3 = tables.clone();
    let c_t3 = calls.clone();
    engine.register_fn("table", move |name: &str, key: i64| -> Dynamic {
        c_t3.set(c_t3.get() + 1);
        find(&t3, name, &key.to_string()).map(Dynamic::from_map).unwrap_or(Dynamic::UNIT)
    });
    let t4 = tables.clone();
    let c_t4 = calls.clone();
    engine.register_fn("table", move |name: &str, key: i64, col: &str| -> Dynamic {
        c_t4.set(c_t4.get() + 1);
        find(&t4, name, &key.to_string()).and_then(|m| m.get(col).cloned()).unwrap_or(Dynamic::UNIT)
    });
    engine.register_fn("refuse", |kind: &str, msg: &str| -> Result<Dynamic, Box<EvalAltResult>> {
        let mut m = Map::new();
        m.insert("kind".into(), Dynamic::from(kind.to_string()));
        m.insert("message".into(), Dynamic::from(msg.to_string()));
        Err(Box::new(EvalAltResult::ErrorRuntime(Dynamic::from_map(m), Position::NONE)))
    });
    let printer_dir = dir.clone();
    let c_print = calls.clone();
    engine.register_fn("code_template", move |fields: Map| -> Result<String, Box<EvalAltResult>> {
        c_print.set(c_print.get() + 1);
        let json: serde_json::Value = from_dynamic(&Dynamic::from_map(fields))?;
        let root = std::env::var("FT_ROOT").unwrap_or_else(|_| ".".into());
        let out = Command::new("python3").args(["-I", &format!("{root}/runtime/fieldtemplate.py"), "print", printer_dir.to_str().unwrap(), &json.to_string()]).output()
            .map_err(|e| e.to_string())?;
        Ok(String::from_utf8_lossy(&out.stdout).trim().to_string())
    });
    let src = std::fs::read_to_string(dir.join("generator.rhai")).unwrap();
    if src.len() > SOURCE_BYTES { fail("script_error", format!("generator.rhai is {} bytes; the limit is {SOURCE_BYTES}", src.len())); }
    let ast = match engine.compile(src) { Ok(x) => x, Err(e) => fail("script_error", e.to_string()) };
    let args: Vec<Dynamic> = json_args.iter().map(|s| to_dynamic(serde_json::from_str::<serde_json::Value>(s).unwrap()).unwrap()).collect();
    let mut scope = Scope::new();
    #[allow(deprecated)]
    let r: Result<Dynamic, Box<EvalAltResult>> = engine.call_fn_raw(&mut scope, &ast, true, true, &func, None, args);
    match r {
        Ok(v) => {
            let j: serde_json::Value = from_dynamic(&v).unwrap();
            let text = j.to_string();
            if text.len() > OUTPUT_BYTES { fail("script_error", format!("result is {} bytes; the limit is {OUTPUT_BYTES}", text.len())); }
            println!("{}", serde_json::json!({"ok": true, "value": j}));
        }
        Err(mut e) => loop {
            match *e {
                EvalAltResult::ErrorInFunctionCall(_, _, inner, _) => e = inner,
                EvalAltResult::ErrorRuntime(d, _) if d.is_map() => {
                    let j: serde_json::Value = from_dynamic(&d).unwrap();
                    fail(j["kind"].as_str().unwrap_or("invalid"), j["message"].as_str().unwrap_or("").to_string());
                }
                EvalAltResult::ErrorTerminated(token, _) => fail("script_error", format!("stopped by a limit: {}", token)),
                other => fail("script_error", other.to_string()),
            }
        },
    }
}
