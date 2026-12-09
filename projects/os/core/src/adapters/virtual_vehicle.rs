//! Veículo virtual (OS-003): estado em memória e determinístico, sem acesso físico.
//! O estado "real" fica separado do observado: com a fonte indisponível a leitura vem
//! desconhecida, e a volta da fonte mostra de novo o estado real.
//! Comportamentos do Cronos 2024 seguem o manual oficial e o relato do proprietário
//! (docs/VEHICLE.md, VEH-MAN-01 e VEH-OBS-01).
use crate::vehicle::{
    check_command, Body, BodyCommand, BodyId, Door, DoorId, Doors, Lock, LockCommand, Opening,
    Outcome, Part, Rejection,
};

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
    /// Vidros e porta-malas na ordem de `BodyId::ALL`: só aberto ou fechado.
    body: [Opening; 5],
    /// Chave em MAR. Os vidros só funcionam assim (manual, pp. B-52 e B-53).
    // shortcut: sem o minuto de vidros depois do STOP; incluir quando o veículo virtual tiver relógio.
    ignition_on: bool,
    /// Se o carro informa a posição dos vidros. No Cronos isso é DESCONHECIDO (VEH-OBS-02).
    window_position_available: bool,
    /// Obstáculo no caminho de cada vidro, para simular o antiesmagamento. O índice do
    /// porta-malas não é usado.
    obstacles: [bool; 5],
}

impl Default for VirtualVehicle {
    /// Estado inicial fixo: fonte disponível, condição segura confirmada, chave em MAR, parado,
    /// portas fechadas e travadas, vidros e porta-malas fechados, posição dos vidros informada,
    /// sem obstáculos, destravamento só do motorista desligado.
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
            body: [Opening::Closed; 5],
            ignition_on: true,
            window_position_available: true,
            obstacles: [false; 5],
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

    /// Vidros e porta-malas como o Cronos OS os lê. A fonte de leitura do veículo vale para
    /// todos; nos vidros, a posição também precisa ser informada pelo carro.
    pub fn observe_body(&self) -> Body {
        Body {
            parts: BodyId::ALL.map(|id| {
                let available =
                    self.available && (id == BodyId::Trunk || self.window_position_available);
                Part {
                    available,
                    opening: if available { self.body[id as usize] } else { Opening::Unknown },
                }
            }),
        }
    }

    /// Muda direto o estado de um vidro ou do porta-malas: botão físico do vidro, tampa
    /// aberta pelo botão ou fechada à mão. Como `set_door_open`, sem as regras do carro.
    pub fn set_body_open(&mut self, id: BodyId, open: bool) {
        self.body[id as usize] = if open { Opening::Open } else { Opening::Closed };
    }

    pub fn set_ignition(&mut self, on: bool) {
        self.ignition_on = on;
    }

    pub fn set_window_position_available(&mut self, available: bool) {
        self.window_position_available = available;
    }

    /// Põe ou tira um obstáculo no caminho de um vidro. Recusa o porta-malas.
    pub fn set_window_obstacle(&mut self, id: BodyId, present: bool) -> Result<(), Rejection> {
        if id == BodyId::Trunk {
            return Err(Rejection::NotSupported);
        }
        self.obstacles[id as usize] = present;
        Ok(())
    }

    pub fn body(&self) -> [Opening; 5] {
        self.body
    }

    pub fn ignition_on(&self) -> bool {
        self.ignition_on
    }

    pub fn window_position_available(&self) -> bool {
        self.window_position_available
    }

    pub fn obstacles(&self) -> [bool; 5] {
        self.obstacles
    }

    /// Comando do Cronos OS para um vidro ou o porta-malas, depois da regra comum.
    /// Vidro: abre ou fecha até o fim, como o toque único. Sem a posição informada, o Core
    /// não sabe o resultado e responde só "enviado".
    /// Porta-malas: só abre, soltando a fechadura como o pedido ao BCM; fechar é à mão.
    pub fn execute_body(&mut self, id: BodyId, command: BodyCommand) -> Result<Outcome, Rejection> {
        check_command(&self.observe(), self.safe_condition)?;
        let i = id as usize;
        if id == BodyId::Trunk {
            if command == BodyCommand::Close {
                return Err(Rejection::NotSupported);
            }
            // A trava elétrica do porta-malas se desativa com o carro em movimento (manual,
            // pp. B-56 e B-57). O limiar real é desconhecido: aqui, qualquer velocidade.
            if self.speed_kmh > 0.0 {
                return Err(Rejection::VehicleMoving);
            }
            self.body[i] = Opening::Open;
            return Ok(Outcome::Confirmed);
        }
        if !self.ignition_on {
            return Err(Rejection::IgnitionOff);
        }
        // Antiesmagamento: o vidro que fecha contra um obstáculo para e volta, e continua aberto.
        let pinched =
            command == BodyCommand::Close && self.body[i] == Opening::Open && self.obstacles[i];
        if !pinched {
            self.body[i] = command.target();
        }
        match (self.window_position_available, pinched) {
            (false, _) => Ok(Outcome::Sent),
            (true, true) => Err(Rejection::PinchProtection),
            (true, false) => Ok(Outcome::Confirmed),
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

    const REAR_LEFT: BodyId = BodyId::WindowRearLeft;

    fn body(vehicle: &VirtualVehicle) -> Vec<(bool, Opening)> {
        vehicle.observe_body().parts.iter().map(|part| (part.available, part.opening)).collect()
    }

    #[test]
    fn vidros_e_porta_malas_comecam_fechados() {
        let vehicle = VirtualVehicle::default();
        assert_eq!(body(&vehicle), [(true, Opening::Closed); 5]);
    }

    #[test]
    fn vidro_abre_e_fecha_pelo_comando() {
        let mut vehicle = VirtualVehicle::default();
        assert_eq!(vehicle.execute_body(REAR_LEFT, BodyCommand::Open), Ok(Outcome::Confirmed));
        assert_eq!(vehicle.observe_body().get(REAR_LEFT).opening, Opening::Open);
        assert_eq!(vehicle.observe_body().get(BodyId::WindowRearRight).opening, Opening::Closed);
        // Repetir confirma de novo, sem alternar.
        assert_eq!(vehicle.execute_body(REAR_LEFT, BodyCommand::Open), Ok(Outcome::Confirmed));
        assert_eq!(vehicle.observe_body().get(REAR_LEFT).opening, Opening::Open);
        assert_eq!(vehicle.execute_body(REAR_LEFT, BodyCommand::Close), Ok(Outcome::Confirmed));
        assert_eq!(body(&vehicle), [(true, Opening::Closed); 5]);
    }

    #[test]
    fn vidro_sem_chave_em_mar_nao_se_move() {
        let mut vehicle = VirtualVehicle::default();
        vehicle.set_ignition(false);
        assert_eq!(vehicle.execute_body(REAR_LEFT, BodyCommand::Open), Err(Rejection::IgnitionOff));
        assert_eq!(vehicle.body()[REAR_LEFT as usize], Opening::Closed);
        // O porta-malas não depende da chave.
        assert_eq!(vehicle.execute_body(BodyId::Trunk, BodyCommand::Open), Ok(Outcome::Confirmed));
    }

    #[test]
    fn sem_posicao_informada_o_comando_so_e_enviado() {
        let mut vehicle = VirtualVehicle::default();
        vehicle.set_window_position_available(false);
        let parts = body(&vehicle);
        assert_eq!(parts[..4], [(false, Opening::Unknown); 4]);
        assert_eq!(parts[4], (true, Opening::Closed)); // o porta-malas continua lido

        assert_eq!(vehicle.execute_body(REAR_LEFT, BodyCommand::Open), Ok(Outcome::Sent));
        assert_eq!(vehicle.body()[REAR_LEFT as usize], Opening::Open); // o vidro real se moveu
        assert_eq!(vehicle.observe_body().get(REAR_LEFT).opening, Opening::Unknown);

        vehicle.set_window_position_available(true);
        assert_eq!(vehicle.observe_body().get(REAR_LEFT).opening, Opening::Open);
    }

    #[test]
    fn antiesmagamento_para_o_vidro_e_ele_continua_aberto() {
        let mut vehicle = VirtualVehicle::default();
        vehicle.set_body_open(REAR_LEFT, true);
        vehicle.set_window_obstacle(REAR_LEFT, true).unwrap();
        assert_eq!(
            vehicle.execute_body(REAR_LEFT, BodyCommand::Close),
            Err(Rejection::PinchProtection)
        );
        assert_eq!(vehicle.observe_body().get(REAR_LEFT).opening, Opening::Open);

        // Sem a posição informada, o Core não sabe que o vidro voltou: só "enviado".
        vehicle.set_window_position_available(false);
        assert_eq!(vehicle.execute_body(REAR_LEFT, BodyCommand::Close), Ok(Outcome::Sent));
        assert_eq!(vehicle.body()[REAR_LEFT as usize], Opening::Open);

        vehicle.set_window_position_available(true);
        vehicle.set_window_obstacle(REAR_LEFT, false).unwrap();
        assert_eq!(vehicle.execute_body(REAR_LEFT, BodyCommand::Close), Ok(Outcome::Confirmed));
        assert_eq!(vehicle.observe_body().get(REAR_LEFT).opening, Opening::Closed);
        assert_eq!(
            vehicle.set_window_obstacle(BodyId::Trunk, true),
            Err(Rejection::NotSupported)
        );
    }

    #[test]
    fn porta_malas_so_abre_e_so_parado() {
        let mut vehicle = VirtualVehicle::default();
        vehicle.set_speed(5.0);
        assert_eq!(
            vehicle.execute_body(BodyId::Trunk, BodyCommand::Open),
            Err(Rejection::VehicleMoving)
        );
        vehicle.set_speed(0.0);
        assert_eq!(vehicle.execute_body(BodyId::Trunk, BodyCommand::Open), Ok(Outcome::Confirmed));
        assert_eq!(vehicle.observe_body().get(BodyId::Trunk).opening, Opening::Open);
        assert_eq!(
            vehicle.execute_body(BodyId::Trunk, BodyCommand::Close),
            Err(Rejection::NotSupported)
        );
        vehicle.set_body_open(BodyId::Trunk, false); // fechado à mão
        assert_eq!(vehicle.observe_body().get(BodyId::Trunk).opening, Opening::Closed);
    }

    #[test]
    fn regra_comum_vale_para_vidros_e_porta_malas() {
        let mut vehicle = VirtualVehicle::default();
        vehicle.set_safe_condition(false);
        assert_eq!(
            vehicle.execute_body(REAR_LEFT, BodyCommand::Open),
            Err(Rejection::UnsafeCondition)
        );
        vehicle.set_safe_condition(true);
        vehicle.set_available(false);
        assert_eq!(body(&vehicle), [(false, Opening::Unknown); 5]);
        assert_eq!(
            vehicle.execute_body(BodyId::Trunk, BodyCommand::Open),
            Err(Rejection::Unavailable)
        );
        assert_eq!(vehicle.body(), [Opening::Closed; 5]);
    }
}
