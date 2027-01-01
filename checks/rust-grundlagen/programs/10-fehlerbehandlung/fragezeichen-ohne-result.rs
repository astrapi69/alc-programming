fn verdopple(eingabe: &str) -> u32 {
    let menge: u32 = eingabe.trim().parse()?;
    menge * 2
}

fn main() {
    println!("{}", verdopple("21"));
}
