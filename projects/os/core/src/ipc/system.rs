//! org.cronos.System1: uptime no contrato de leitura do protótipo (marco 0.1).
use std::path::PathBuf;

pub struct System {
    pub source: PathBuf,
}

#[zbus::interface(name = "org.cronos.System1")]
impl System {
    /// Leitura no contrato do protótipo. `value` só vale com `status` "available".
    #[zbus(out_args("id", "status", "value", "unit", "source", "observed_at_unix_ms"))]
    fn read_uptime(&self) -> (String, String, f64, String, String, i64) {
        let uptime = crate::system::read_uptime(&self.source);
        let (status, value, observed_at_unix_ms) = match (uptime, super::now_unix_ms()) {
            (Some(seconds), Some(time)) => ("available", seconds, time),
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
