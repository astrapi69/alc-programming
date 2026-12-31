use std::collections::HashMap;

fn main() {
    let mut preise: Vec<u32> = Vec::new();
    preise.push(3);
    preise.push(2);
    preise.push(3);
    println!("{} Preise, zuerst {}", preise.len(), preise[0]);

    let mut summe = 0;
    for preis in &preise {
        summe += preis;
    }
    println!("Summe: {summe}");

    let letzter = preise.pop();
    println!("{letzter:?}, noch {}", preise.len());
    println!("Platz 5: {:?}", preise.get(5));

    let mut mengen: HashMap<&str, u32> = HashMap::new();
    for ware in ["Tee", "Brot", "Tee"] {
        *mengen.entry(ware).or_insert(0) += 1;
    }
    println!("Tee: {:?}", mengen.get("Tee"));
    println!("Salz: {:?}", mengen.get("Salz"));
}
