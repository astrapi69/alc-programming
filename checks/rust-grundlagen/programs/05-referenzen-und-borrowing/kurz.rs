fn erweitern(text: &mut String, zusatz: &str) {
    text.push_str(zusatz);
}

fn main() {
    let mut zeile = String::from("Hallo");
    erweitern(&mut zeile, ", Welt");
    println!("{zeile}");
}
