use std::num::ParseIntError;

fn verdopple(eingabe: &str) -> Result<u32, ParseIntError> {
    let menge: u32 = eingabe.trim().parse()?;
    Ok(menge * 2)
}

fn anteil(summe: u32, personen: u32) -> u32 {
    if personen == 0 {
        panic!("Niemand da zum Teilen");
    }
    summe / personen
}

fn main() {
    match verdopple(" 21 ") {
        Ok(wert) => println!("Doppelt: {wert}"),
        Err(fehler) => println!("Fehler: {fehler}"),
    }

    match verdopple("viel") {
        Ok(wert) => println!("Doppelt: {wert}"),
        Err(fehler) => println!("Fehler: {fehler}"),
    }

    let sicher = verdopple("x").unwrap_or(0);
    println!("Ersatzwert: {sicher}");

    println!("Anteil: {}", anteil(42, 2));
    println!("Anteil: {}", anteil(42, 0));
}
