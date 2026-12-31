fn anrede(name: &str) -> String {
    let mut text = String::from("Hallo, ");
    text.push_str(name);
    text.push('!');
    text
}

fn main() {
    let voll = String::from("Ada Lovelace");
    let vorname = &voll[..3];
    let nachname = &voll[4..];
    println!("{vorname} | {nachname}");

    let satz = anrede(vorname);
    println!("{satz}");
    println!("{}", anrede("Welt"));

    let stadt = "Köln";
    println!("{} Bytes, {} Zeichen", stadt.len(), stadt.chars().count());

    let zahlen = [10, 20, 30, 40];
    let mitte = &zahlen[1..3];
    println!("{mitte:?}");
}
