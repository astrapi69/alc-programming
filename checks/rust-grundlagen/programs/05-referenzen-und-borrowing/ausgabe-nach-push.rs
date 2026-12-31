fn anzahl_zeichen(text: &String) -> usize {
    text.len()
}

fn erweitern(text: &mut String, zusatz: &str) {
    text.push_str(zusatz);
}

fn main() {
    let mut zeile = String::from("Hallo");
    let vorher = anzahl_zeichen(&zeile);
    erweitern(&mut zeile, ", Welt");
    let nachher = anzahl_zeichen(&zeile);
    println!("{zeile}: {vorher} -> {nachher}");

    let erste = &zeile;
    let zweite = &zeile;

    let schreibend = &mut zeile;
    schreibend.push('!');
    println!("{erste} / {zweite}");
    println!("{zeile}");
}
