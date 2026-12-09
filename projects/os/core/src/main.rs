//! Cronos Core: serviço D-Bus do Cronos OS. Só inicialização; a lógica fica nos módulos.
//! Uso: cronos-core [--veiculo-virtual] [fonte-do-uptime]
//! - A fonte padrão do uptime é /proc/uptime; outra fonte serve para testar dado indisponível.
//! - --veiculo-virtual serve as portas (Doors1), os vidros e o porta-malas (Body1) e o
//!   controle do simulador (Simulator1). Sem a opção, o Core não oferece estado nem comando
//!   de veículo.
use std::path::PathBuf;
use std::sync::{Arc, Mutex};
use std::{env, thread};

mod ipc;
mod system;
mod vehicle;
mod adapters {
    pub mod virtual_vehicle;
}

use adapters::virtual_vehicle::VirtualVehicle;

const VIRTUAL_VEHICLE_FLAG: &str = "--veiculo-virtual";

fn main() -> zbus::Result<()> {
    let (flags, args): (Vec<_>, Vec<_>) =
        env::args_os().skip(1).partition(|arg| *arg == VIRTUAL_VEHICLE_FLAG);
    let source = args
        .into_iter()
        .next()
        .map_or_else(|| PathBuf::from(system::UPTIME_SOURCE), PathBuf::from);

    let mut builder = zbus::blocking::connection::Builder::session()?
        .serve_at(ipc::SYSTEM_PATH, ipc::system::System { source })?;
    if !flags.is_empty() {
        let vehicle = Arc::new(Mutex::new(VirtualVehicle::default()));
        builder = builder
            .serve_at(ipc::DOORS_PATH, ipc::doors::Doors { vehicle: vehicle.clone() })?
            .serve_at(ipc::BODY_PATH, ipc::body::BodyService { vehicle: vehicle.clone() })?
            .serve_at(ipc::SIMULATOR_PATH, ipc::simulator::Simulator { vehicle })?;
    }
    let _connection = builder.name(ipc::BUS_NAME)?.build()?;
    loop {
        thread::park();
    }
}
