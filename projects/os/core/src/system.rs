//! Domínio sistema: tempo de atividade lido do Linux (marco 0.1).
use std::fs;
use std::path::Path;

pub const UPTIME_SOURCE: &str = "/proc/uptime";

/// Segundos desde o boot, ou None se a fonte faltar ou vier fora do formato.
pub fn read_uptime(source: &Path) -> Option<f64> {
    fs::read_to_string(source)
        .ok()
        .and_then(|contents| parse_uptime_seconds(&contents))
}

fn parse_uptime_seconds(contents: &str) -> Option<f64> {
    let seconds = contents.split_whitespace().next()?.parse::<f64>().ok()?;
    (seconds.is_finite() && seconds >= 0.0).then_some(seconds)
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
