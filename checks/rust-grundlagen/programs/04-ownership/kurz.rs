fn main() {
    let titel = String::from("Bericht");
    let kopie = titel.clone();
    let neuer_besitzer = titel;
    println!("{neuer_besitzer} und {kopie}");
}
