fn gesamtpreis(anzahl: u32, einzelpreis: f64) -> f64 {
    anzahl as f64 * einzelpreis
}

fn main() {
    let artikel: (&str, u32, f64) = ("Tee", 3, 2.5);
    let (name, anzahl, einzelpreis) = artikel;
    let preis = gesamtpreis(anzahl, einzelpreis);
    println!("{anzahl} x {name}: {preis} Euro");

    let wochen: [u32; 3] = [4, 7, 5];
    let erste = wochen[0];
    let erfasst = wochen.len();
    println!("Woche 1: {erste}, erfasst: {erfasst}");

    let teuer: bool = preis > 5.0;
    let marke: char = 'T';
    println!("Teuer: {teuer}, Marke: {marke}");
}
