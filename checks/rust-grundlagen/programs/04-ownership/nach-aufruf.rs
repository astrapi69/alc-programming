fn drucke(text: String) {
    println!("Gedruckt: {text}");
}

fn main() {
    let titel = String::from("Bericht");
    let kopie = titel.clone();
    let neuer_besitzer = titel;
    println!("{neuer_besitzer} und {kopie}");

    let seiten = 12;
    let seiten_kopie = seiten;
    println!("{seiten} und {seiten_kopie}");

    drucke(kopie);
    println!("{kopie}");

    {
        let notiz = String::from("Entwurf");
        println!("Im Block: {notiz}");
    }
    println!("Block verlassen");
}
