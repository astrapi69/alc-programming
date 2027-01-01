fn main() {
    let verweis;
    {
        let text = String::from("Hallo");
        verweis = &text;
    }
    println!("{verweis}");
}
