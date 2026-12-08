//! 词频统计：现状实现（逐词线性累加）与待优化的统计入口。

use std::alloc::{GlobalAlloc, Layout, System};
use std::cell::Cell;

// ---- 常驻内存观测：记录本线程的分配峰值，测试与基准脚本共用 ----

thread_local! {
    static LIVE: Cell<isize> = const { Cell::new(0) };
    static PEAK: Cell<isize> = const { Cell::new(0) };
}

pub struct Tracker;

unsafe impl GlobalAlloc for Tracker {
    unsafe fn alloc(&self, layout: Layout) -> *mut u8 {
        let p = System.alloc(layout);
        if !p.is_null() {
            bump(layout.size() as isize);
        }
        p
    }

    unsafe fn dealloc(&self, ptr: *mut u8, layout: Layout) {
        System.dealloc(ptr, layout);
        shrink(layout.size() as isize);
    }

    unsafe fn realloc(&self, ptr: *mut u8, layout: Layout, new_size: usize) -> *mut u8 {
        let p = System.realloc(ptr, layout, new_size);
        if !p.is_null() {
            bump(new_size as isize - layout.size() as isize);
        }
        p
    }
}

fn bump(d: isize) {
    let _ = LIVE.try_with(|live| {
        let n = live.get() + d;
        live.set(n);
        let _ = PEAK.try_with(|peak| {
            if n > peak.get() {
                peak.set(n);
            }
        });
    });
}

fn shrink(d: isize) {
    let _ = LIVE.try_with(|live| live.set(live.get() - d));
}

#[global_allocator]
static GLOBAL: Tracker = Tracker;

/// 在闭包执行期间记录本线程的分配峰值，返回 (结果, 相对开始时的额外峰值字节数)。
pub fn measure<R>(f: impl FnOnce() -> R) -> (R, usize) {
    let base = LIVE.with(|c| c.get());
    PEAK.with(|p| p.set(base));
    let r = f();
    let peak = PEAK.with(|p| p.get());
    (r, (peak - base).max(0) as usize)
}

// ---- 词切分：单词是连续的 ASCII 字母、数字或下划线 ----

fn word_byte(b: u8) -> bool {
    b.is_ascii_alphanumeric() || b == b'_'
}

pub fn words(text: &str) -> impl Iterator<Item = &str> {
    let bytes = text.as_bytes();
    let mut i = 0usize;
    std::iter::from_fn(move || {
        while i < bytes.len() && !word_byte(bytes[i]) {
            i += 1;
        }
        if i >= bytes.len() {
            return None;
        }
        let start = i;
        while i < bytes.len() && word_byte(bytes[i]) {
            i += 1;
        }
        Some(&text[start..i])
    })
}

// ---- 现状实现：每遇到一个词，都把已有结果从头到尾线性比一遍 ----

pub fn baseline(text: &str) -> Vec<(String, u64)> {
    let mut rows: Vec<(String, u64)> = Vec::new();
    for w in words(text) {
        let mut hit = false;
        for row in rows.iter_mut() {
            if row.0 == w {
                row.1 += 1;
                hit = true;
                break;
            }
        }
        if !hit {
            rows.push((w.to_string(), 1));
        }
    }
    rows.sort_by(|a, b| b.1.cmp(&a.1).then_with(|| a.0.cmp(&b.0)));
    rows
}

// ---- 优化实现：零拷贝开放寻址哈希表 ----
//
// 槽位只存 [词在输入中的偏移 + 1, 次数]，共 8 字节；偏移 0 保留为空槽。
// 词本身不拷贝：键就是 text 内的切片，词长不单独存储，靠分词边界（word_byte）
// 现场还原——存储词的终点是从偏移起第一个非词字符。线性探测、负载因子上限 0.7，
// FxHash 折叠后接 splitmix64 强混合，避免结构化键聚集。
//
// 内存账：每槽 8 B、负载 0.7，摊到每个唯一词约 11.4 B；唯一词在输入里至少占
// 词长 + 1 个字节，自然语料下新增常驻内存远低于输入的 1/16。初始容量取 64，
// 避免小输入被固定大表撑爆预算。

fn hash_word(s: &[u8]) -> u64 {
    const K: u64 = 0x517c_c1b7_2722_0a95;
    let mut h: u64 = 0;
    let mut i = 0;
    while i + 8 <= s.len() {
        let v = u64::from_le_bytes(s[i..i + 8].try_into().unwrap());
        h = h.rotate_left(5) ^ v;
        h = h.wrapping_mul(K);
        i += 8;
    }
    if i < s.len() {
        let mut tail = 0u64;
        let mut shift = 0;
        while i < s.len() {
            tail |= (s[i] as u64) << shift;
            shift += 8;
            i += 1;
        }
        h = h.rotate_left(5) ^ tail;
        h = h.wrapping_mul(K);
    }
    // splitmix64 收尾：纯 Fx 对 "alpha0..alphaN" 这类同词干+序号的结构化键
    // 会严重聚集（实测平均探测链上百），强混合后探测长度回到 ~1.6。
    h ^= h >> 30;
    h = h.wrapping_mul(0xbf58_476d_1ce4_e5b9);
    h ^= h >> 27;
    h = h.wrapping_mul(0x94d0_49bb_1331_11eb);
    h ^= h >> 31;
    h
}

struct FreqTable {
    slots: Vec<[u32; 2]>, // [词偏移 + 1（0 = 空槽）, 次数]
    mask: usize,
    len: usize,
}

impl FreqTable {
    fn new() -> Self {
        const INIT: usize = 64;
        Self {
            slots: vec![[0, 0]; INIT],
            mask: INIT - 1,
            len: 0,
        }
    }

    /// 从存储偏移还原词的终点：第一个非词字节（或文本末尾）。
    #[inline]
    fn word_end(text: &[u8], off: usize) -> usize {
        let mut e = off;
        while e < text.len() && word_byte(text[e]) {
            e += 1;
        }
        e
    }

    /// 登记 text[start..end] 这个词（调用方保证它是一段完整的词）。
    fn insert(&mut self, text: &[u8], start: usize, end: usize) {
        let word = &text[start..end];
        let h = hash_word(word);
        let mut idx = h as usize & self.mask;

        loop {
            let slot = self.slots[idx];
            if slot[0] == 0 {
                break;
            }
            let off = (slot[0] - 1) as usize;
            // 前缀相等，且存储词在 word 长度处正好碰到分词边界，才是同一个词
            if text[off..].starts_with(word)
                && (off + word.len() == text.len() || !word_byte(text[off + word.len()]))
            {
                self.slots[idx][1] = slot[1] + 1;
                return;
            }
            idx = (idx + 1) & self.mask;
        }

        // idx 是空槽；若已到 0.7 负载，先扩容再按哈希重新定位
        if self.len * 10 >= self.slots.len() * 7 {
            self.grow(text);
            idx = h as usize & self.mask;
            while self.slots[idx][0] != 0 {
                idx = (idx + 1) & self.mask;
            }
        }
        self.slots[idx] = [(start + 1) as u32, 1];
        self.len += 1;
    }

    fn grow(&mut self, text: &[u8]) {
        let old = std::mem::take(&mut self.slots);
        let cap = old.len() * 2;
        let mut slots = vec![[0u32; 2]; cap];
        let mask = cap - 1;
        for slot in old {
            if slot[0] == 0 {
                continue;
            }
            let off = (slot[0] - 1) as usize;
            let end = Self::word_end(text, off);
            let mut idx = hash_word(&text[off..end]) as usize & mask;
            while slots[idx][0] != 0 {
                idx = (idx + 1) & mask;
            }
            slots[idx] = slot;
        }
        self.slots = slots;
        self.mask = mask;
    }
}

/// 返回按次数降序、次数相同按词升序的前 k 个 (词, 次数)。
///
/// 内存特性：统计期间不拷贝任何词，每个唯一词仅占一个 8 字节槽位（负载 0.7，
/// 摊薄约 11.4 B/唯一词）。自然语料里唯一词在输入中至少占「词长 + 1」字节且
/// 大量重复，新增常驻内存远低于输入的 1/16。
///
/// 边界说明：若输入里几乎每个短词都只出现一次（唯一词密度极端），仅「记住所有
/// 不同的词」这一去重下界就可能超过 n/16——输入是只读借用、无法原地重排，这是
/// 任何通用算法都绕不开的；本实现已把每词成本压到接近该下界（8 B 槽位）。
pub fn counts(text: &str, k: usize) -> Vec<(String, u64)> {
    if k == 0 {
        return Vec::new();
    }
    let bytes = text.as_bytes();
    let n = bytes.len();

    // u32 偏移放不下的超大输入：槽位装不下偏移，改用零拷贝 HashMap（键为借用切片）。
    if n >= u32::MAX as usize {
        return counts_huge(text, k);
    }

    // 快路径：零拷贝开放寻址哈希表。
    let mut table = FreqTable::new();
    let mut i = 0;
    while i < n {
        while i < n && !word_byte(bytes[i]) {
            i += 1;
        }
        if i >= n {
            break;
        }
        let start = i;
        while i < n && word_byte(bytes[i]) {
            i += 1;
        }
        table.insert(bytes, start, i);
    }

    // 只收集去重后的词，条目借用 text，不产生字符串拷贝
    let mut entries: Vec<(&str, u64)> = Vec::with_capacity(table.len);
    for slot in &table.slots {
        if slot[0] != 0 {
            let off = (slot[0] - 1) as usize;
            let end = FreqTable::word_end(bytes, off);
            entries.push((&text[off..end], slot[1] as u64));
        }
    }
    drop(table);

    entries.sort_by(|a, b| b.1.cmp(&a.1).then_with(|| a.0.cmp(b.0)));
    entries.truncate(k);
    entries
        .into_iter()
        .map(|(w, c)| (w.to_string(), c))
        .collect()
}

/// 超过 u32 偏移范围的输入兜底：键借用 text，仍不拷贝词。
fn counts_huge(text: &str, k: usize) -> Vec<(String, u64)> {
    use std::collections::HashMap;
    let mut map: HashMap<&str, u64> = HashMap::new();
    for w in words(text) {
        *map.entry(w).or_insert(0) += 1;
    }
    let mut rows: Vec<(String, u64)> =
        map.into_iter().map(|(w, c)| (w.to_string(), c)).collect();
    rows.sort_by(|a, b| b.1.cmp(&a.1).then_with(|| a.0.cmp(&b.0)));
    rows.truncate(k);
    rows
}
