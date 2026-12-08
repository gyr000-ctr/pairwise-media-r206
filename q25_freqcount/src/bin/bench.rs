use std::time::Instant;

use q25_freqcount::{baseline, counts, measure};

fn corpus(seed: u64, tokens: usize) -> String {
    const STEMS: [&str; 8] = [
        "alpha", "beta", "gamma", "delta", "omega", "sigma", "kappa", "lambda",
    ];
    let vocab: Vec<String> = (0..1200)
        .map(|i| format!("{}{}", STEMS[i % STEMS.len()], i))
        .collect();
    let mut s = seed | 1;
    let mut out = String::with_capacity(tokens * 10);
    for i in 0..tokens {
        s = s
            .wrapping_mul(6364136223846793005)
            .wrapping_add(1442695040888963407);
        out.push_str(&vocab[((s >> 33) as usize) % vocab.len()]);
        match (s >> 11) % 10 {
            0 => out.push('\n'),
            1 => out.push_str(" , "),
            2 => out.push_str("; "),
            _ => out.push(' '),
        }
        if i % 211 == 0 {
            out.push_str("— ");
        }
    }
    out
}

fn main() {
    let tokens = 300_000usize;
    let text = corpus(20261209, tokens);
    let bytes = text.len();

    let t0 = Instant::now();
    let base = baseline(&text);
    let ms_base = t0.elapsed().as_secs_f64() * 1e3;

    let t0 = Instant::now();
    let (top, peak) = measure(|| counts(&text, 20));
    let ms_new = t0.elapsed().as_secs_f64() * 1e3;

    let budget = bytes / 16;
    let same = base.len() >= top.len() && top == base[..top.len()].to_vec();
    println!(
        "freq bytes={} unique={} tokens={} top={} same={}",
        bytes,
        base.len(),
        tokens,
        top.len(),
        same
    );
    println!(
        "freq ms_base={:.3} ms_new={:.3} speedup={:.2}x",
        ms_base,
        ms_new,
        ms_base / ms_new.max(1e-9)
    );
    println!(
        "freq peak_extra={} B budget={} B within={}",
        peak,
        budget,
        peak <= budget
    );
}
