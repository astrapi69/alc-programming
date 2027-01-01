fn main() {
    let mut zeile = String::from("Hallo");
    let erste = &zeile;
    let schreibend = &mut zeile;
    schreibend.push('!');
    println!("{erste}");
}
