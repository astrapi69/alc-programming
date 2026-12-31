fn erweitern(text: &String, zusatz: &str) {
    text.push_str(zusatz);
}

fn main() {
    let zeile = String::from("Hallo");
    erweitern(&zeile, ", Welt");
    println!("{zeile}");
}
