fn rabatt(code: &str) -> Option<u32> {
    if code == "TREU" { Some(3) } else { None }
}

fn main() {
    let preis = 10 - rabatt("TREU");
    println!("{preis}");
}
