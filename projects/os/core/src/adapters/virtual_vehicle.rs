//! Veículo virtual (OS-003): estado em memória e determinístico, sem acesso físico.
//! O estado "real" fica separado do observado: com a fonte indisponível a leitura vem
//! desconhecida, e a volta da fonte mostra de novo o estado real.
//! Comportamentos do Cronos 2024 seguem o manual oficial e o relato do proprietário
//! (docs/VEHICLE.md, VEH-MAN-01 e VEH-OBS-01).
use crate::vehicle::{check_command, Door, DoorId, Doors, Lock, LockCommand, Opening, Rejection};

/// Origem informada em todas as leituras do veículo virtual.
pub const SOURCE: &str = "simulator";

/// "Autoclose": trava as portas ao chegar a cerca de 20 km/h (manual, p. B-13).
pub const AUTO_LOCK_SPEED_KMH: f64 = 20.0;

/// Porta do motorista no Cronos vendido no Brasil (manual, p. B-14).
pub const DRIVER_DOOR: DoorId = DoorId::FrontLeft;

pub struct VirtualVehicle {
    doors: [Door; 4],
    available: bool,
    safe_condition: bool,
    speed_kmh: f64,
    /// Opção "Destrav. remot." do menu Portas e Travas (manual, p. C-10). Desligada como no
    /// carro do proprietário hoje.
    driver_only_unlock: bool,
}

impl Default for VirtualVehicle {
    /// Estado inicial fixo: fonte disponível, condição segura confirmada, parado, portas
    /// fechadas e travadas, destravamento só do motorista desligado.
    fn default() -> Self {
        Self {
            doors: [Door {
                opening: Opening::Closed,
                lock: Lock::Locked,
            }; 4],
            available: true,
            safe_condition: true,
            speed_kmh: 0.0,
            driver_only_unlock: false,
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

    // Estado real, sem a máscara da fonte indisponível: só para o painel de desenvolvimento.
    pub fn doors(&self) -> [Door; 4] {
        self.doors
    }

    pub fn available(&self) -> bool {
        self.available
    }

    pub fn safe_condition(&self) -> bool {
        self.safe_condition
    }

    pub fn speed_kmh(&self) -> f64 {
        self.speed_kmh
    }

    pub fn driver_only_unlock(&self) -> bool {
        self.driver_only_unlock
    }

    pub fn set_driver_only_unlock(&mut self, enabled: bool) {
        self.driver_only_unlock = enabled;
    }

    /// Muda a velocidade. Ao passar de abaixo para a partir de 20 km/h com as quatro portas
    /// fechadas, trava todas. Uma vez por passagem: destravar depois, ainda rápido, não
    /// trava de novo até a velocidade cair e subir outra vez.
    pub fn set_speed(&mut self, kmh: f64) {
        let crossed = self.speed_kmh < AUTO_LOCK_SPEED_KMH && kmh >= AUTO_LOCK_SPEED_KMH;
        self.speed_kmh = kmh;
        if crossed && self.doors.iter().all(|door| door.opening == Opening::Closed) {
            self.set_all_locks(Lock::Locked);
        }
    }

    /// Botão de travar da chave: trava as quatro, mesmo com porta aberta (manual, p. B-14).
    /// É ação física no carro, então não passa pela regra dos comandos do Cronos OS e
    /// acontece mesmo com a fonte de leitura indisponível.
    pub fn press_key_lock(&mut self) {
        self.set_all_locks(Lock::Locked);
    }

    /// Botão de destravar da chave. Com a opção ligada, o primeiro toque destrava só a porta
    /// do motorista e o seguinte destrava as quatro (manual, p. B-6).
    // shortcut: sem janela de tempo entre os toques; incluir quando o tempo real for medido.
    pub fn press_key_unlock(&mut self) {
        if self.driver_only_unlock && self.doors[DRIVER_DOOR as usize].lock != Lock::Unlocked {
            self.doors[DRIVER_DOOR as usize].lock = Lock::Unlocked;
        } else {
            self.set_all_locks(Lock::Unlocked);
        }
    }

    /// Comando do Cronos OS: trava ou destrava as quatro portas, se a regra comum permitir.
    /// Equivale ao botão central do painel, que não depende da opção da chave.
    pub fn execute(&mut self, command: LockCommand) -> Result<(), Rejection> {
        check_command(&self.observe(), self.safe_condition)?;
        self.set_all_locks(command.target());
        Ok(())
    }

    fn set_all_locks(&mut self, lock: Lock) {
        for door in &mut self.doors {
            door.lock = lock;
        }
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
    fn trava_sozinho_ao_chegar_a_20_kmh() {
        let mut vehicle = VirtualVehicle::default();
        vehicle.execute(LockCommand::Unlock).unwrap();
        vehicle.set_speed(19.9);
        assert_eq!(locks(&vehicle), [Lock::Unlocked; 4]);
        vehicle.set_speed(20.0);
        assert_eq!(locks(&vehicle), [Lock::Locked; 4]);

        // Destravado em movimento, não trava de novo sem a velocidade cair e subir.
        vehicle.execute(LockCommand::Unlock).unwrap();
        vehicle.set_speed(60.0);
        assert_eq!(locks(&vehicle), [Lock::Unlocked; 4]);
        vehicle.set_speed(5.0);
        vehicle.set_speed(25.0);
        assert_eq!(locks(&vehicle), [Lock::Locked; 4]);
    }

    #[test]
    fn nao_trava_sozinho_com_porta_aberta() {
        let mut vehicle = VirtualVehicle::default();
        vehicle.execute(LockCommand::Unlock).unwrap();
        vehicle.set_door_open(DoorId::RearRight, true);
        vehicle.set_speed(30.0);
        assert_eq!(locks(&vehicle), [Lock::Unlocked; 4]);
    }

    #[test]
    fn chave_destrava_as_quatro_por_padrao() {
        let mut vehicle = VirtualVehicle::default();
        vehicle.press_key_unlock();
        assert_eq!(locks(&vehicle), [Lock::Unlocked; 4]);
        vehicle.set_door_open(DoorId::FrontRight, true);
        vehicle.press_key_lock(); // trava mesmo com porta aberta
        assert_eq!(locks(&vehicle), [Lock::Locked; 4]);
    }

    #[test]
    fn chave_com_destravamento_so_do_motorista() {
        let mut vehicle = VirtualVehicle::default();
        vehicle.set_driver_only_unlock(true);
        vehicle.press_key_unlock();
        assert_eq!(
            locks(&vehicle),
            [Lock::Unlocked, Lock::Locked, Lock::Locked, Lock::Locked]
        );
        vehicle.press_key_unlock();
        assert_eq!(locks(&vehicle), [Lock::Unlocked; 4]);

        // O comando do Cronos OS não depende da opção da chave.
        vehicle.execute(LockCommand::Lock).unwrap();
        vehicle.execute(LockCommand::Unlock).unwrap();
        assert_eq!(locks(&vehicle), [Lock::Unlocked; 4]);
    }

    #[test]
    fn chave_funciona_com_a_fonte_indisponivel() {
        let mut vehicle = VirtualVehicle::default();
        vehicle.set_available(false);
        vehicle.press_key_unlock();
        assert_eq!(locks(&vehicle), [Lock::Unknown; 4]);
        vehicle.set_available(true);
        assert_eq!(locks(&vehicle), [Lock::Unlocked; 4]);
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
