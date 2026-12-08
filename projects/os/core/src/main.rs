//! Cronos Core: serviço D-Bus somente leitura do marco 0.1.
//! Uso: cronos-core [fonte]. A fonte padrão é /proc/uptime; outra fonte serve para testar
//! a resposta de dado indisponível.
use std::path::PathBuf;
use std::time::{SystemTime, UNIX_EPOCH};
use std::{env, fs, thread};

const UPTIME_SOURCE: &str = "/proc/uptime";
// Nomes provisórios, a revisar antes do empacotamento no AGL.
const BUS_NAME: &str = "org.cronos.Core";
const OBJECT_PATH: &str = "/org/cronos/Core/System";

fn parse_uptime_seconds(contents: &str) -> Option<f64> {
    let seconds = contents.split_whitespace().next()?.parse::<f64>().ok()?;
    (seconds.is_finite() && seconds >= 0.0).then_some(seconds)
}

struct System {
    source: PathBuf,
}

#[zbus::interface(name = "org.cronos.System1")]
impl System {
    /// Leitura no contrato do protótipo. `value` só vale com `status` "available".
    #[zbus(out_args("id", "status", "value", "unit", "source", "observed_at_unix_ms"))]
    fn read_uptime(&self) -> (String, String, f64, String, String, i64) {
        let uptime = fs::read_to_string(&self.source)
            .ok()
            .and_then(|contents| parse_uptime_seconds(&contents));
        let observed_at = SystemTime::now().duration_since(UNIX_EPOCH).ok();
        let (status, value, observed_at_unix_ms) = match (uptime, observed_at) {
            (Some(seconds), Some(time)) => ("available", seconds, time.as_millis() as i64),
            _ => ("unavailable", 0.0, 0),
        };
        (
            "system.uptime".into(),
            status.into(),
            value,
            "s".into(),
            self.source.display().to_string(),
            observed_at_unix_ms,
        )
    }
}

fn main() -> zbus::Result<()> {
    let source = env::args_os()
        .nth(1)
        .map_or_else(|| PathBuf::from(UPTIME_SOURCE), PathBuf::from);
    let _connection = zbus::blocking::connection::Builder::session()?
        .serve_at(OBJECT_PATH, System { source })?
        .name(BUS_NAME)?
        .build()?;
    loop {
        thread::park();
    }
}

#[cfg(test)]
mod tests {
    use super::parse_uptime_seconds;

    #[test]
    fn le_o_primeiro_campo() {
        assert_eq!(parse_uptime_seconds("14.89 52.10\n"), Some(14.89));
    }

    #[test]
    fn recusa_conteudo_invalido() {
        for contents in ["", "\n", "abc 1.0", "-1.0 2.0", "NaN 1.0", "inf 1.0"] {
            assert_eq!(parse_uptime_seconds(contents), None, "{contents:?}");
        }
    }
}
