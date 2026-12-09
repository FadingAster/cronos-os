//! org.cronos.Simulator1: controle do veículo virtual para testes e desenvolvimento.
//! Servido só com --veiculo-virtual; as mudanças chegam aos clientes pelo Changed do Doors1
//! e do Body1.
use zbus::{fdo, Connection};

use super::{apply, Shared};
use crate::adapters::virtual_vehicle::VirtualVehicle;
use crate::vehicle::{BodyId, DoorId};

pub struct Simulator {
    pub vehicle: Shared,
}

impl Simulator {
    async fn change(&self, conn: &Connection, change: impl FnOnce(&mut VirtualVehicle) + Send) -> fdo::Result<()> {
        apply(&self.vehicle, conn, change).await;
        Ok(())
    }
}

fn body_id(id: &str) -> fdo::Result<BodyId> {
    BodyId::parse(id).ok_or_else(|| fdo::Error::InvalidArgs(format!("peça desconhecida: {id}")))
}

/// Uma porta no estado real: (id, open, lock).
type TrueDoor = (String, String, String);
/// Um vidro ou o porta-malas no estado real: (id, open, obstacle).
type TruePart = (String, String, bool);

#[zbus::interface(name = "org.cronos.Simulator1")]
impl Simulator {
    /// Estado real do veículo virtual, inclusive o que a fonte indisponível esconde.
    #[zbus(out_args(
        "doors",
        "available",
        "safe_condition",
        "speed_kmh",
        "driver_only_unlock",
        "parts",
        "ignition_on",
        "window_position_available"
    ))]
    fn read_state(&self) -> (Vec<TrueDoor>, bool, bool, f64, bool, Vec<TruePart>, bool, bool) {
        let vehicle = self.vehicle.lock().expect("veículo virtual");
        let doors = DoorId::ALL
            .iter()
            .map(|&id| {
                let door = vehicle.doors()[id as usize];
                (id.as_str().into(), door.opening.as_str().into(), door.lock.as_str().into())
            })
            .collect();
        let parts = BodyId::ALL
            .iter()
            .map(|&id| {
                let i = id as usize;
                (id.as_str().into(), vehicle.body()[i].as_str().into(), vehicle.obstacles()[i])
            })
            .collect();
        (
            doors,
            vehicle.available(),
            vehicle.safe_condition(),
            vehicle.speed_kmh(),
            vehicle.driver_only_unlock(),
            parts,
            vehicle.ignition_on(),
            vehicle.window_position_available(),
        )
    }

    /// Abre (true) ou fecha (false) uma porta.
    async fn set_door_open(
        &self,
        door: String,
        open: bool,
        #[zbus(connection)] conn: &Connection,
    ) -> fdo::Result<()> {
        let id = DoorId::parse(&door)
            .ok_or_else(|| fdo::Error::InvalidArgs(format!("porta desconhecida: {door}")))?;
        self.change(conn, move |vehicle| vehicle.set_door_open(id, open)).await
    }

    /// Liga ou desliga a fonte de leitura do veículo: portas, vidros e porta-malas.
    async fn set_available(&self, available: bool, #[zbus(connection)] conn: &Connection) -> fdo::Result<()> {
        self.change(conn, move |vehicle| vehicle.set_available(available)).await
    }

    /// Confirma ou retira a condição segura simulada que os comandos exigem.
    async fn set_safe_condition(
        &self,
        confirmed: bool,
        #[zbus(connection)] conn: &Connection,
    ) -> fdo::Result<()> {
        self.change(conn, move |vehicle| vehicle.set_safe_condition(confirmed)).await
    }

    /// Velocidade em km/h, finita e não negativa. A partir de 20 km/h trava as portas.
    async fn set_speed(&self, kmh: f64, #[zbus(connection)] conn: &Connection) -> fdo::Result<()> {
        if !kmh.is_finite() || kmh < 0.0 {
            return Err(fdo::Error::InvalidArgs(format!("velocidade inválida: {kmh}")));
        }
        self.change(conn, move |vehicle| vehicle.set_speed(kmh)).await
    }

    /// Liga ou desliga a opção "Destrav. remot." (destravar só o motorista pela chave).
    async fn set_driver_only_unlock(
        &self,
        enabled: bool,
        #[zbus(connection)] conn: &Connection,
    ) -> fdo::Result<()> {
        self.change(conn, move |vehicle| vehicle.set_driver_only_unlock(enabled)).await
    }

    /// Botão de travar da chave.
    async fn press_key_lock(&self, #[zbus(connection)] conn: &Connection) -> fdo::Result<()> {
        self.change(conn, |vehicle| vehicle.press_key_lock()).await
    }

    /// Botão de destravar da chave.
    async fn press_key_unlock(&self, #[zbus(connection)] conn: &Connection) -> fdo::Result<()> {
        self.change(conn, |vehicle| vehicle.press_key_unlock()).await
    }

    /// Abre (true) ou fecha (false) um vidro ou o porta-malas direto, como o botão físico
    /// ou a mão, sem as regras do comando.
    async fn set_body_open(&self, id: String, open: bool, #[zbus(connection)] conn: &Connection) -> fdo::Result<()> {
        let id = body_id(&id)?;
        self.change(conn, move |vehicle| vehicle.set_body_open(id, open)).await
    }

    /// Chave em MAR (true) ou em STOP (false).
    async fn set_ignition(&self, on: bool, #[zbus(connection)] conn: &Connection) -> fdo::Result<()> {
        self.change(conn, move |vehicle| vehicle.set_ignition(on)).await
    }

    /// Se o carro informa a posição dos vidros.
    async fn set_window_position_available(
        &self,
        available: bool,
        #[zbus(connection)] conn: &Connection,
    ) -> fdo::Result<()> {
        self.change(conn, move |vehicle| vehicle.set_window_position_available(available)).await
    }

    /// Põe (true) ou tira (false) um obstáculo no caminho de um vidro. O porta-malas é
    /// recusado com InvalidArgs.
    async fn set_window_obstacle(
        &self,
        window: String,
        present: bool,
        #[zbus(connection)] conn: &Connection,
    ) -> fdo::Result<()> {
        let id = body_id(&window)?;
        apply(&self.vehicle, conn, move |vehicle| vehicle.set_window_obstacle(id, present))
            .await
            .map_err(|_| fdo::Error::InvalidArgs(format!("não é um vidro: {window}")))
    }
}
