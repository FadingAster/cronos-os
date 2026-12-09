//! Fronteira D-Bus do Core: nomes no barramento e conversão para os contratos.
//! Nomes provisórios, a revisar antes do empacotamento no AGL.
pub mod doors;
pub mod simulator;
pub mod system;

use std::time::{SystemTime, UNIX_EPOCH};

pub const BUS_NAME: &str = "org.cronos.Core";
pub const SYSTEM_PATH: &str = "/org/cronos/Core/System";
pub const DOORS_PATH: &str = "/org/cronos/Core/Doors";
pub const SIMULATOR_PATH: &str = "/org/cronos/Core/Simulator";

/// Instante atual em ms desde a época Unix, ou None com o relógio antes dela.
pub fn now_unix_ms() -> Option<i64> {
    let time = SystemTime::now().duration_since(UNIX_EPOCH).ok()?;
    Some(time.as_millis() as i64)
}
