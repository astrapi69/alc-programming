fn main() {
    let mut runde = 0;
    let ergebnis = loop {
        runde += 1;
        if runde * 3 > 10 {
            break runde;
        }
    };
    println!("{ergebnis}");
}
