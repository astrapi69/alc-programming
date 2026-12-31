#[derive(Debug)]
struct Konto {
    inhaber: String,
    stand: i64,
}

impl Konto {
    fn neu(inhaber: &str) -> Konto {
        Konto {
            inhaber: String::from(inhaber),
            stand: 0,
        }
    }

    fn einzahlen(&mut self, betrag: i64) {
        self.stand += betrag;
    }

    fn ist_leer(&self) -> bool {
        self.stand == 0
    }
}

fn main() {
    let mut konto = Konto::neu("Ada");
    println!("Leer: {}", konto.ist_leer());

    konto.einzahlen(250);
    konto.einzahlen(50);
    println!("{}: {}", konto.inhaber, konto.stand);
    println!("{konto.stand}");
}
