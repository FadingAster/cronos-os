//! Veículo virtual (OS-003): estado em memória e determinístico, sem acesso físico.
//! O estado "real" fica separado do observado: com a fonte indisponível a leitura vem
//! desconhecida, e a volta da fonte mostra de novo o estado real.
use crate::vehicle::{check_command, Door, DoorId, Doors, Lock, LockCommand, Opening, Rejection};

/// Origem informada em todas as leituras do veículo virtual.
pub const SOURCE: &str = "simulator";

pub struct VirtualVehicle {
    doors: [Door; 4],
    available: bool,
    safe_condition: bool,
}

impl Default for VirtualVehicle {
    /// Estado inicial fixo: fonte disponível, condição segura confirmada, portas fechadas e travadas.
    fn default() -> Self {
        Self {
            doors: [Door {
                opening: Opening::Closed,
                lock: Lock::Locked,
            }; 4],
            available: true,
            safe_condition: true,
        }
    }
}

impl VirtualVehicle {
    pub fn observe(&self) -> Doors {
        let unknown = Door {
            opening: Opening::Unknown,
            lock: Lock::Unknown,
        };
        Doors {
            available: self.available,
            doors: if self.available { self.doors } else { [unknown; 4] },
        }
    }

    pub fn set_door_open(&mut self, id: DoorId, open: bool) {
        self.doors[id as usize].opening = if open { Opening::Open } else { Opening::Closed };
    }

    pub fn set_available(&mut self, available: bool) {
        self.available = available;
    }

    pub fn set_safe_condition(&mut self, confirmed: bool) {
        self.safe_condition = confirmed;
    }

    /// Trava ou destrava as quatro portas, se a regra comum permitir.
    pub fn execute(&mut self, command: LockCommand) -> Result<(), Rejection> {
        check_command(&self.observe(), self.safe_condition)?;
        for door in &mut self.doors {
            door.lock = command.target();
        }
        Ok(())
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    fn openings(vehicle: &VirtualVehicle) -> Vec<Opening> {
        vehicle.observe().doors.iter().map(|door| door.opening).collect()
    }

    fn locks(vehicle: &VirtualVehicle) -> Vec<Lock> {
        vehicle.observe().doors.iter().map(|door| door.lock).collect()
    }

    #[test]
    fn estado_inicial_fixo() {
        let vehicle = VirtualVehicle::default();
        assert!(vehicle.observe().available);
        assert_eq!(openings(&vehicle), [Opening::Closed; 4]);
        assert_eq!(locks(&vehicle), [Lock::Locked; 4]);
    }

    #[test]
    fn portas_mudam_de_forma_independente() {
        let mut vehicle = VirtualVehicle::default();
        vehicle.set_door_open(DoorId::RearLeft, true);
        assert_eq!(
            openings(&vehicle),
            [Opening::Closed, Opening::Closed, Opening::Open, Opening::Closed]
        );
        vehicle.set_door_open(DoorId::RearLeft, false);
        assert_eq!(openings(&vehicle), [Opening::Closed; 4]);
    }

    #[test]
    fn travar_e_destravar() {
        let mut vehicle = VirtualVehicle::default();
        assert_eq!(vehicle.execute(LockCommand::Unlock), Ok(()));
        assert_eq!(locks(&vehicle), [Lock::Unlocked; 4]);
        // Repetir o mesmo comando confirma de novo, sem alternar.
        assert_eq!(vehicle.execute(LockCommand::Unlock), Ok(()));
        assert_eq!(locks(&vehicle), [Lock::Unlocked; 4]);
        assert_eq!(vehicle.execute(LockCommand::Lock), Ok(()));
        assert_eq!(locks(&vehicle), [Lock::Locked; 4]);
    }

    #[test]
    fn fonte_indisponivel_esconde_o_estado_e_rejeita_comandos() {
        let mut vehicle = VirtualVehicle::default();
        vehicle.set_door_open(DoorId::FrontLeft, true);
        vehicle.set_available(false);
        assert!(!vehicle.observe().available);
        assert_eq!(openings(&vehicle), [Opening::Unknown; 4]);
        assert_eq!(locks(&vehicle), [Lock::Unknown; 4]);
        assert_eq!(
            vehicle.execute(LockCommand::Unlock),
            Err(Rejection::Unavailable)
        );

        vehicle.set_available(true);
        assert_eq!(openings(&vehicle)[0], Opening::Open);
        assert_eq!(locks(&vehicle), [Lock::Locked; 4]);
    }

    #[test]
    fn sem_condicao_segura_nada_muda() {
        let mut vehicle = VirtualVehicle::default();
        vehicle.set_safe_condition(false);
        assert_eq!(
            vehicle.execute(LockCommand::Unlock),
            Err(Rejection::UnsafeCondition)
        );
        assert_eq!(locks(&vehicle), [Lock::Locked; 4]);
    }
}
