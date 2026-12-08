use std::collections::HashSet;
use std::time::Instant;

use q25_freqcount::{baseline, counts, measure};

/// 按种子造语料：1200 个词、分隔符混杂，另夹带非 ASCII 字符。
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

fn word(w: &str, c: u64) -> (String, u64) {
    (w.to_string(), c)
}

#[test]
fn small_literal_cases() {
    assert_eq!(
        counts("a b a c a b", 2),
        vec![word("a", 3), word("b", 2)]
    );
    assert_eq!(counts("a b a c a b", 1), vec![word("a", 3)]);
    assert!(counts("", 20).is_empty());
    assert!(counts(" , ; \n\t", 20).is_empty());
    assert!(counts("a b", 0).is_empty());
}

#[test]
fn ties_sort_by_word_ascending() {
    let got = counts("b c a b c a d", 10);
    assert_eq!(
        got,
        vec![word("a", 2), word("b", 2), word("c", 2), word("d", 1)]
    );
}

#[test]
fn tokenizer_keeps_ascii_words_only() {
    let got = counts("x_1,x_1 x-1 9_alpha\n中文β x_1", 10);
    assert_eq!(
        got,
        vec![
            word("x_1", 3),
            word("1", 1),
            word("9_alpha", 1),
            word("x", 1),
        ]
    );
}

#[test]
fn matches_current_implementation() {
    let text = corpus(7, 5000);
    assert_eq!(counts(&text, 10_000), baseline(&text));
    assert_eq!(counts(&text, 20), baseline(&text)[..20].to_vec());
}

#[test]
fn ordering_and_totals_hold() {
    let text = corpus(11, 5000);
    let all = counts(&text, 10_000);
    let top = counts(&text, 20);
    assert_eq!(top, all[..20].to_vec());
    let total: u64 = all.iter().map(|kv| kv.1).sum();
    assert_eq!(total, 5000, "所有词的次数之和应等于词数");
    assert!(all.windows(2).all(|w| w[0].1 > w[1].1
        || (w[0].1 == w[1].1 && w[0].0 < w[1].0)));
    assert_eq!(all.iter().map(|kv| kv.0.clone()).collect::<HashSet<_>>().len(), all.len());
}

#[test]
fn beats_baseline_by_8x() {
    let text = corpus(3, 300_000);
    let mut base = f64::INFINITY;
    for _ in 0..2 {
        let t = Instant::now();
        let out = baseline(&text);
        std::hint::black_box(&out);
        base = base.min(t.elapsed().as_secs_f64());
    }
    let mut new = f64::INFINITY;
    for _ in 0..3 {
        let t = Instant::now();
        let out = counts(&text, 20);
        std::hint::black_box(&out);
        new = new.min(t.elapsed().as_secs_f64());
    }
    assert!(
        base / new >= 8.0,
        "加速比 {:.2}x 未到 8x（基准 {:.3} ms，当前 {:.3} ms）",
        base / new,
        base * 1e3,
        new * 1e3
    );
}

#[test]
fn extra_memory_within_budget() {
    let text = corpus(5, 300_000);
    let budget = text.len() / 16;
    let (got, peak) = measure(|| counts(&text, 20));
    assert_eq!(got.len(), 20);
    assert!(
        peak <= budget,
        "新增常驻内存 {} B 超过输入字节数 1/16（{} B）",
        peak,
        budget
    );
}
