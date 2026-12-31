enum Versand {
    Abholung,
    Paket(u32),
    Express { kilo: u32, zone: u32 },
}

fn kosten(versand: Versand) -> u32 {
    match versand {
        Versand::Abholung => 0,
        Versand::Paket(kilo) => 4 + kilo,
        Versand::Express { kilo, zone } => 10 + kilo * zone,
    }
}

fn rabatt(code: &str) -> Option<u32> {
    if code == "TREU" {
        Some(3)
    } else {
        None
    }
}

fn main() {
    let paket = Versand::Paket(2);
    let express = Versand::Express { kilo: 3, zone: 2 };
    println!("Abholung: {}", kosten(Versand::Abholung));
    println!("Paket: {}", kosten(paket));
    println!("Express: {}", kosten(express));

    if let Some(abzug) = rabatt("SOMMER") {
        println!("Rabatt: {abzug}");
    }

    let ohne = rabatt("FALSCH").unwrap_or(0);
    println!("Ohne Code: {ohne}");
}
