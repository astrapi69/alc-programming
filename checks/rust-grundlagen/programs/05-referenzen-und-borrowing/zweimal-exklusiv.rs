fn main() {
    let mut zeile = String::from("Hallo");
    let a = &mut zeile;
    let b = &mut zeile;
    a.push('!');
    b.push('?');
    println!("{zeile}");
}
