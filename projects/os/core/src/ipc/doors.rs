//! org.cronos.Doors1: portas e travas (OS-002 e OS-004). Leitura, comandos explícitos e o
//! sinal Changed. Servido só no modo de veículo virtual.
use zbus::object_server::SignalContext;
use zbus::Connection;

use super::{apply, Shared};
use crate::adapters::virtual_vehicle::SOURCE;
use crate::vehicle::{DoorId, Doors as Observed, LockCommand};

/// Uma porta no contrato: (id, status, open, lock, source, observed_at_unix_ms).
pub type Reading = (String, String, String, String, String, i64);

/// As quatro portas, sempre na ordem de `DoorId::ALL`. Sem fonte (ou sem relógio) o
/// status é "unavailable" e o instante é 0.
pub fn readings(doors: &Observed) -> Vec<Reading> {
    let time = super::now_unix_ms().filter(|_| doors.available);
    let status = if time.is_some() { "available" } else { "unavailable" };
    DoorId::ALL
        .iter()
        .map(|&id| {
            let door = doors.get(id);
            (
                id.as_str().into(),
                status.into(),
                door.opening.as_str().into(),
                door.lock.as_str().into(),
                SOURCE.into(),
                time.unwrap_or(0),
            )
        })
        .collect()
}

async fn command(vehicle: &Shared, conn: &Connection, command: LockCommand) -> (String, String) {
    match apply(vehicle, conn, |vehicle| vehicle.execute(command)).await {
        Ok(()) => ("confirmed".into(), String::new()),
        Err(rejection) => ("rejected".into(), rejection.as_str().into()),
    }
}

pub struct Doors {
    pub vehicle: Shared,
}

#[zbus::interface(name = "org.cronos.Doors1")]
impl Doors {
    #[zbus(out_args("doors"))]
    fn read_doors(&self) -> Vec<Reading> {
        readings(&self.vehicle.lock().expect("veículo virtual").observe())
    }

    /// Trava as quatro portas. Responde depois da execução: ("confirmed", "") ou
    /// ("rejected", motivo).
    #[zbus(out_args("result", "reason"))]
    async fn lock(&self, #[zbus(connection)] conn: &Connection) -> (String, String) {
        command(&self.vehicle, conn, LockCommand::Lock).await
    }

    /// Destrava as quatro portas, com a mesma resposta de `Lock`.
    #[zbus(out_args("result", "reason"))]
    async fn unlock(&self, #[zbus(connection)] conn: &Connection) -> (String, String) {
        command(&self.vehicle, conn, LockCommand::Unlock).await
    }

    /// Estado completo das portas, emitido a cada mudança observada.
    #[zbus(signal)]
    pub async fn changed(ctxt: &SignalContext<'_>, doors: Vec<Reading>) -> zbus::Result<()>;
}
