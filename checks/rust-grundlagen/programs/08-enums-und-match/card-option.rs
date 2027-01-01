fn main() {
    let fund: Option<u32> = Some(7);
    if let Some(zahl) = fund {
        println!("{zahl}");
    }
}
