use std::collections::HashMap;

fn main() {
    let mut mengen: HashMap<&str, u32> = HashMap::new();
    for ware in ["Tee", "Brot", "Tee"] {
        *mengen.entry(ware).or_insert(0) += 1;
    }
    println!("Tee: {:?}", mengen.get("Tee"));
}
