fn main() {
    let grenze = 20;
    let mut summe = 0;
    let mut runde = 0;

    let ergebnis = loop {
        runde += 1;
        summe += runde * 3;
        if summe > grenze {
            break runde;
        }
    };
    println!("Über {grenze} nach {ergebnis} Runden, Summe {summe}");

    let stufe = if summe >= 30 { "hoch" } else { "mittel" };
    println!("Stufe: {stufe}");

    for nummer in 1..=4 {
        println!("Runde {nummer}: {}", nummer * 3);
    }

    let mut rest = summe;
    while rest >= 10 {
        rest -= 10;
    }
    println!("Rest: {rest}");
}
