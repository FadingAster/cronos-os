//! org.cronos.Body1: vidros e porta-malas (OS-007). Leitura, comandos explícitos e o sinal
//! Changed. Servido só no modo de veículo virtual.
use zbus::object_server::SignalContext;
use zbus::{fdo, Connection};

use super::{apply, Shared};
use crate::adapters::virtual_vehicle::SOURCE;
use crate::vehicle::{Body, BodyCommand, BodyId};

/// Um vidro ou o porta-malas no contrato: (id, status, open, source, observed_at_unix_ms).
pub type Reading = (String, String, String, String, i64);

/// Os quatro vidros e o porta-malas, sempre na ordem de `BodyId::ALL`. Peça sem leitura
/// (ou sem relógio) vem com status "unavailable", estado "unknown" e instante 0.
pub fn readings(body: &Body) -> Vec<Reading> {
    let now = super::now_unix_ms();
    BodyId::ALL
        .iter()
        .map(|&id| {
            let part = body.get(id);
            let time = now.filter(|_| part.available);
            (
                id.as_str().into(),
                if time.is_some() { "available" } else { "unavailable" }.into(),
                part.opening.as_str().into(),
                SOURCE.into(),
                time.unwrap_or(0),
            )
        })
        .collect()
}

async fn command(
    vehicle: &Shared,
    conn: &Connection,
    id: &str,
    command: BodyCommand,
) -> fdo::Result<(String, String)> {
    let id = BodyId::parse(id).ok_or_else(|| fdo::Error::InvalidArgs(format!("peça desconhecida: {id}")))?;
    Ok(match apply(vehicle, conn, |vehicle| vehicle.execute_body(id, command)).await {
        Ok(outcome) => (outcome.as_str().into(), String::new()),
        Err(rejection) => ("rejected".into(), rejection.as_str().into()),
    })
}

pub struct BodyService {
    pub vehicle: Shared,
}

#[zbus::interface(name = "org.cronos.Body1")]
impl BodyService {
    #[zbus(out_args("parts"))]
    fn read_body(&self) -> Vec<Reading> {
        readings(&self.vehicle.lock().expect("veículo virtual").observe_body())
    }

    /// Abre um vidro até o fim ou solta o porta-malas. Responde depois da execução:
    /// ("confirmed", "") se a leitura mostra o resultado, ("sent", "") se o carro não informa
    /// a posição do vidro, ou ("rejected", motivo). Id fora do contrato é erro InvalidArgs.
    #[zbus(out_args("result", "reason"))]
    async fn open(&self, id: String, #[zbus(connection)] conn: &Connection) -> fdo::Result<(String, String)> {
        command(&self.vehicle, conn, &id, BodyCommand::Open).await
    }

    /// Fecha um vidro até o fim, com a mesma resposta de `Open`. O porta-malas só fecha à
    /// mão: ("rejected", "not_supported").
    #[zbus(out_args("result", "reason"))]
    async fn close(&self, id: String, #[zbus(connection)] conn: &Connection) -> fdo::Result<(String, String)> {
        command(&self.vehicle, conn, &id, BodyCommand::Close).await
    }

    /// Estado completo dos vidros e do porta-malas, emitido a cada mudança observada.
    #[zbus(signal)]
    pub async fn changed(ctxt: &SignalContext<'_>, parts: Vec<Reading>) -> zbus::Result<()>;
}
