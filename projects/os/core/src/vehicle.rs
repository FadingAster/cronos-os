//! Domínio veículo: portas e travas (OS-002), vidros e porta-malas (OS-007). Define o modelo
//! e a regra comum de comando; os estados vêm de um adaptador, hoje só o veículo virtual.
//! A granularidade física do travamento do Cronos é desconhecida: a trava é informada por
//! porta, e o comando vale para o veículo inteiro.

/// As quatro portas. A ordem de `ALL` é a ordem do contrato e o índice em `Doors::doors`.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum DoorId {
    FrontLeft,
    FrontRight,
    RearLeft,
    RearRight,
}

impl DoorId {
    pub const ALL: [DoorId; 4] = [
        Self::FrontLeft,
        Self::FrontRight,
        Self::RearLeft,
        Self::RearRight,
    ];

    pub fn as_str(self) -> &'static str {
        match self {
            Self::FrontLeft => "door.front_left",
            Self::FrontRight => "door.front_right",
            Self::RearLeft => "door.rear_left",
            Self::RearRight => "door.rear_right",
        }
    }

    pub fn parse(id: &str) -> Option<Self> {
        Self::ALL.into_iter().find(|door| door.as_str() == id)
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Opening {
    Open,
    Closed,
    Unknown,
}

impl Opening {
    pub fn as_str(self) -> &'static str {
        match self {
            Self::Open => "open",
            Self::Closed => "closed",
            Self::Unknown => "unknown",
        }
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Lock {
    Locked,
    Unlocked,
    Unknown,
}

impl Lock {
    pub fn as_str(self) -> &'static str {
        match self {
            Self::Locked => "locked",
            Self::Unlocked => "unlocked",
            Self::Unknown => "unknown",
        }
    }
}

/// Abertura e trava são estados separados: porta fechada não implica travada.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Door {
    pub opening: Opening,
    pub lock: Lock,
}

/// Estado observado. Com `available` falso, as portas vêm como desconhecidas.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Doors {
    pub available: bool,
    pub doors: [Door; 4],
}

impl Doors {
    pub fn get(&self, id: DoorId) -> Door {
        self.doors[id as usize]
    }
}

/// Comando explícito. Não existe alternância implícita.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum LockCommand {
    Lock,
    Unlock,
}

impl LockCommand {
    pub fn target(self) -> Lock {
        match self {
            Self::Lock => Lock::Locked,
            Self::Unlock => Lock::Unlocked,
        }
    }
}

/// Os quatro vidros elétricos e o porta-malas. A ordem de `ALL` é a ordem do contrato e o
/// índice no estado do adaptador.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum BodyId {
    WindowFrontLeft,
    WindowFrontRight,
    WindowRearLeft,
    WindowRearRight,
    Trunk,
}

impl BodyId {
    pub const ALL: [BodyId; 5] = [
        Self::WindowFrontLeft,
        Self::WindowFrontRight,
        Self::WindowRearLeft,
        Self::WindowRearRight,
        Self::Trunk,
    ];

    pub fn as_str(self) -> &'static str {
        match self {
            Self::WindowFrontLeft => "window.front_left",
            Self::WindowFrontRight => "window.front_right",
            Self::WindowRearLeft => "window.rear_left",
            Self::WindowRearRight => "window.rear_right",
            Self::Trunk => "trunk",
        }
    }

    pub fn parse(id: &str) -> Option<Self> {
        Self::ALL.into_iter().find(|part| part.as_str() == id)
    }
}

/// Um vidro ou o porta-malas lido. Sem leitura, `available` é falso e o estado vem
/// desconhecido. Vidro "open" é qualquer posição que não seja fechado.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Part {
    pub available: bool,
    pub opening: Opening,
}

/// Estado observado dos vidros e do porta-malas, na ordem de `BodyId::ALL`.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub struct Body {
    pub parts: [Part; 5],
}

impl Body {
    pub fn get(&self, id: BodyId) -> Part {
        self.parts[id as usize]
    }
}

/// Comando explícito para um vidro ou o porta-malas.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum BodyCommand {
    Open,
    Close,
}

impl BodyCommand {
    pub fn target(self) -> Opening {
        match self {
            Self::Open => Opening::Open,
            Self::Close => Opening::Closed,
        }
    }
}

/// Comando aceito: confirmado pela leitura, ou só enviado quando o carro não informa o
/// estado da peça (posição dos vidros desconhecida). "Enviado" nunca é sucesso confirmado.
#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Outcome {
    Confirmed,
    Sent,
}

impl Outcome {
    pub fn as_str(self) -> &'static str {
        match self {
            Self::Confirmed => "confirmed",
            Self::Sent => "sent",
        }
    }
}

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Rejection {
    Unavailable,
    UnsafeCondition,
    IgnitionOff,
    VehicleMoving,
    PinchProtection,
    NotSupported,
}

impl Rejection {
    pub fn as_str(self) -> &'static str {
        match self {
            Self::Unavailable => "unavailable",
            Self::UnsafeCondition => "unsafe_condition",
            Self::IgnitionOff => "ignition_off",
            Self::VehicleMoving => "vehicle_moving",
            Self::PinchProtection => "pinch_protection",
            Self::NotSupported => "not_supported",
        }
    }
}

/// Regra comum a qualquer adaptador: sem fonte disponível ou sem condição segura
/// confirmada, o comando é rejeitado antes de chegar ao veículo.
pub fn check_command(doors: &Doors, safe_condition: bool) -> Result<(), Rejection> {
    if !doors.available {
        return Err(Rejection::Unavailable);
    }
    if !safe_condition {
        return Err(Rejection::UnsafeCondition);
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;

    const CLOSED_LOCKED: Door = Door {
        opening: Opening::Closed,
        lock: Lock::Locked,
    };

    #[test]
    fn identificadores_vao_e_voltam() {
        for id in DoorId::ALL {
            assert_eq!(DoorId::parse(id.as_str()), Some(id));
        }
        assert_eq!(DoorId::parse("door.trunk"), None);
        assert_eq!(DoorId::parse(""), None);
        for id in BodyId::ALL {
            assert_eq!(BodyId::parse(id.as_str()), Some(id));
        }
        assert_eq!(BodyId::parse("door.front_left"), None);
        assert_eq!(BodyId::parse("window"), None);
    }

    #[test]
    fn comando_exige_fonte_e_condicao_segura() {
        let available = Doors {
            available: true,
            doors: [CLOSED_LOCKED; 4],
        };
        let unavailable = Doors {
            available: false,
            ..available
        };
        assert_eq!(check_command(&available, true), Ok(()));
        assert_eq!(
            check_command(&available, false),
            Err(Rejection::UnsafeCondition)
        );
        assert_eq!(check_command(&unavailable, true), Err(Rejection::Unavailable));
        assert_eq!(check_command(&unavailable, false), Err(Rejection::Unavailable));
    }
}
