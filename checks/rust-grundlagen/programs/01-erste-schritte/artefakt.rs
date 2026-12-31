fn main() {
    let spiel = "Kniffel";
    let mut punkte = 10;
    println!("Spiel: {spiel}");
    println!("Start: {punkte}");

    punkte = punkte + 5;
    println!("Nach dem Wurf: {punkte}");

    let punkte = punkte * 2;
    println!("Verdoppelt: {punkte}");

    let punkte = "viele";
    println!("Als Text: {punkte}");
}
