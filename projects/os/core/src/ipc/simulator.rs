//! org.cronos.Simulator1: controle do veículo virtual para testes e desenvolvimento.
//! Servido só com --veiculo-virtual; as mudanças chegam aos clientes pelo Doors1.Changed.
use zbus::object_server::SignalContext;
use zbus::{fdo, Connection};

use super::doors::{apply, Shared};
use super::DOORS_PATH;
use crate::adapters::virtual_vehicle::VirtualVehicle;
use crate::vehicle::DoorId;

pub struct Simulator {
    pub vehicle: Shared,
}

impl Simulator {
    async fn change(
        &self,
        conn: &Connection,
        change: impl FnOnce(&mut VirtualVehicle) + Send,
    ) -> fdo::Result<()> {
        let ctxt = SignalContext::new(conn, DOORS_PATH).map_err(|e| fdo::Error::Failed(e.to_string()))?;
        apply(&self.vehicle, &ctxt, change).await;
        Ok(())
    }
}

/// Uma porta no estado real: (id, open, lock).
type TrueDoor = (String, String, String);

#[zbus::interface(name = "org.cronos.Simulator1")]
impl Simulator {
    /// Estado real do veículo virtual, inclusive o que a fonte indisponível esconde.
    #[zbus(out_args("doors", "available", "safe_condition", "speed_kmh", "driver_only_unlock"))]
    fn read_state(&self) -> (Vec<TrueDoor>, bool, bool, f64, bool) {
        let vehicle = self.vehicle.lock().expect("veículo virtual");
        let doors = DoorId::ALL
            .iter()
            .map(|&id| {
                let door = vehicle.doors()[id as usize];
                (id.as_str().into(), door.opening.as_str().into(), door.lock.as_str().into())
            })
            .collect();
        (
            doors,
            vehicle.available(),
            vehicle.safe_condition(),
            vehicle.speed_kmh(),
            vehicle.driver_only_unlock(),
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

    /// Liga ou desliga a fonte dos estados das portas.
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
}
