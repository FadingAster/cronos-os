//! Fronteira D-Bus do Core: nomes no barramento e conversão para os contratos.
//! Nomes provisórios, a revisar antes do empacotamento no AGL.
pub mod body;
pub mod doors;
pub mod simulator;
pub mod system;

use std::sync::{Arc, Mutex};
use std::time::{SystemTime, UNIX_EPOCH};

use zbus::object_server::SignalContext;
use zbus::Connection;

use crate::adapters::virtual_vehicle::VirtualVehicle;

pub const BUS_NAME: &str = "org.cronos.Core";
pub const SYSTEM_PATH: &str = "/org/cronos/Core/System";
pub const DOORS_PATH: &str = "/org/cronos/Core/Doors";
pub const BODY_PATH: &str = "/org/cronos/Core/Body";
pub const SIMULATOR_PATH: &str = "/org/cronos/Core/Simulator";

// shortcut: o IPC usa o veículo virtual direto; trocar por um trait quando existir o adaptador real.
pub type Shared = Arc<Mutex<VirtualVehicle>>;

/// Instante atual em ms desde a época Unix, ou None com o relógio antes dela.
pub fn now_unix_ms() -> Option<i64> {
    let time = SystemTime::now().duration_since(UNIX_EPOCH).ok()?;
    Some(time.as_millis() as i64)
}

/// Aplica uma mudança no veículo virtual e emite o Changed de cada interface cujo estado
/// observado mudou: Doors1 e Body1.
pub async fn apply<T>(
    vehicle: &Shared,
    conn: &Connection,
    change: impl FnOnce(&mut VirtualVehicle) -> T,
) -> T {
    let (result, doors, body) = {
        let mut vehicle = vehicle.lock().expect("veículo virtual");
        let (doors_before, body_before) = (vehicle.observe(), vehicle.observe_body());
        let result = change(&mut vehicle);
        let (doors_after, body_after) = (vehicle.observe(), vehicle.observe_body());
        (
            result,
            (doors_after != doors_before).then(|| doors::readings(&doors_after)),
            (body_after != body_before).then(|| body::readings(&body_after)),
        )
    };
    if let Some(readings) = doors {
        let sent = match SignalContext::new(conn, DOORS_PATH) {
            Ok(ctxt) => doors::Doors::changed(&ctxt, readings).await,
            Err(error) => Err(error),
        };
        if let Err(error) = sent {
            eprintln!("cronos-core: falha ao emitir Doors1.Changed: {error}");
        }
    }
    if let Some(readings) = body {
        let sent = match SignalContext::new(conn, BODY_PATH) {
            Ok(ctxt) => body::BodyService::changed(&ctxt, readings).await,
            Err(error) => Err(error),
        };
        if let Err(error) = sent {
            eprintln!("cronos-core: falha ao emitir Body1.Changed: {error}");
        }
    }
    result
}
