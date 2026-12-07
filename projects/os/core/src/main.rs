use std::fs;
use std::time::{SystemTime, UNIX_EPOCH};

const UPTIME_SOURCE: &str = "/proc/uptime";

fn read_uptime_seconds() -> Option<f64> {
    let contents = fs::read_to_string(UPTIME_SOURCE).ok()?;
    let seconds = contents.split_whitespace().next()?.parse::<f64>().ok()?;
    (seconds.is_finite() && seconds >= 0.0).then_some(seconds)
}

fn main() {
    let uptime = read_uptime_seconds();
    let observed_at = SystemTime::now().duration_since(UNIX_EPOCH).ok();
    let (status, value, observed_at_unix_ms) = match (uptime, observed_at) {
        (Some(seconds), Some(time)) => (
            "available",
            seconds.to_string(),
            time.as_millis().to_string(),
        ),
        _ => ("unavailable", "null".into(), "null".into()),
    };

    println!(
        "{{\"id\":\"system.uptime\",\"status\":\"{status}\",\"value\":{value},\
         \"unit\":\"s\",\"source\":\"{UPTIME_SOURCE}\",\"observed_at_unix_ms\":{observed_at_unix_ms}}}"
    );
}
