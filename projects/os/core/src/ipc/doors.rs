//! org.cronos.Doors1: portas e travas (OS-002 e OS-004). Leitura, comandos explícitos e o
//! sinal Changed. Servido só no modo de veículo virtual.
use std::sync::{Arc, Mutex};

use zbus::object_server::SignalContext;

use crate::adapters::virtual_vehicle::{VirtualVehicle, SOURCE};
use crate::vehicle::{DoorId, Doors as Observed, LockCommand};

/// Uma porta no contrato: (id, status, open, lock, source, observed_at_unix_ms).
pub type Reading = (String, String, String, String, String, i64);

// shortcut: o IPC usa o veículo virtual direto; trocar por um trait quando existir o adaptador real.
pub type Shared = Arc<Mutex<VirtualVehicle>>;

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

/// Aplica uma mudança no veículo virtual e emite Changed se o estado observado mudou.
pub async fn apply<T>(
    vehicle: &Shared,
    ctxt: &SignalContext<'_>,
    change: impl FnOnce(&mut VirtualVehicle) -> T,
) -> T {
    let (result, changed) = {
        let mut vehicle = vehicle.lock().expect("veículo virtual");
        let before = vehicle.observe();
        let result = change(&mut vehicle);
        let after = vehicle.observe();
        (result, (after != before).then(|| readings(&after)))
    };
    if let Some(doors) = changed {
        if let Err(error) = Doors::changed(ctxt, doors).await {
            eprintln!("cronos-core: falha ao emitir Doors1.Changed: {error}");
        }
    }
    result
}

async fn command(vehicle: &Shared, ctxt: &SignalContext<'_>, command: LockCommand) -> (String, String) {
    match apply(vehicle, ctxt, |vehicle| vehicle.execute(command)).await {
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
    async fn lock(&self, #[zbus(signal_context)] ctxt: SignalContext<'_>) -> (String, String) {
        command(&self.vehicle, &ctxt, LockCommand::Lock).await
    }

    /// Destrava as quatro portas, com a mesma resposta de `Lock`.
    #[zbus(out_args("result", "reason"))]
    async fn unlock(&self, #[zbus(signal_context)] ctxt: SignalContext<'_>) -> (String, String) {
        command(&self.vehicle, &ctxt, LockCommand::Unlock).await
    }

    /// Estado completo das portas, emitido a cada mudança observada.
    #[zbus(signal)]
    pub async fn changed(ctxt: &SignalContext<'_>, doors: Vec<Reading>) -> zbus::Result<()>;
}
