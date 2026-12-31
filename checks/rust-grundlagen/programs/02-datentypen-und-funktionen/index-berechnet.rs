fn main() {
    let wochen = [4, 7, 5];
    let stelle = std::env::args().count() + 2;
    let wert = wochen[stelle];
    println!("{wert}");
}
