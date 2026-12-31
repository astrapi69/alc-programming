#[derive(Debug)]
struct Konto {
    stand: i64,
}

fn main() {
    let konto = Konto { stand: 300 };
    println!("{konto}");
}
