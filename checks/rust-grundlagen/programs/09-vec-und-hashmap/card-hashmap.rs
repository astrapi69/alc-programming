fn main() {
    use std::collections::HashMap;

    let mut jahre = HashMap::new();
    jahre.insert("Ada", 36);
    println!("{:?}", jahre.get("Ada"));
}
