fn gesamtpreis(anzahl: u32, einzelpreis: f64) -> f64 {
    anzahl as f64 * einzelpreis;
}

fn main() {
    let preis = gesamtpreis(3, 2.5);
    println!("{preis} Euro");
}
