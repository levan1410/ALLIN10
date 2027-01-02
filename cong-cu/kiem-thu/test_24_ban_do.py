"""Gói 2: bản đồ kĩ năng (du-lieu/ban-do.txt, engine/ban-do.js) và bài đầu vào (#hoc/dau-vao)."""
import json
import subprocess
from chay import mo, bo_cuc, expect, GOC


def test_ban_do_node():
    """Kiểm logic thuần của engine/ban-do.js trong Node: đọc, vòng lặp, thiếu prereq, quy tắc tạm vững."""
    code = r"""
const assert = require('assert');
const fs = require('fs');
const B = require('./engine/ban-do.js');

const txt = fs.readFileSync('du-lieu/ban-do.txt', 'utf8');
const r = B.doc(txt);
assert.strictEqual(r.loi.length, 0, JSON.stringify(r.loi));
assert.ok(r.ds.length >= 100 && r.ds.length <= 150, 'so ki nang: ' + r.ds.length);
const u1 = r.ds.filter(x => x.uuTien === 1);
assert.ok(u1.length >= 50 && u1.length <= 75, 'uu tien 1: ' + u1.length);

// Phát hiện lỗi: trùng mã, thiếu cần trước, vòng lặp, sai cột
assert.ok(B.doc('T-01 | A | toan-12/bai/x | - | TN | 1\nT-01 | B | toan-12/bai/y | - | TN | 1').loi.length > 0);
assert.ok(B.doc('T-01 | A | toan-12/bai/x | Z-99 | TN | 1').loi.length > 0);
assert.ok(B.doc('T-01 | A | toan-12/bai/x | T-02 | TN | 1\nT-02 | B | toan-12/bai/y | T-01 | TN | 1').loi.length > 0);
assert.ok(B.doc('T-01 | Thieu cot | toan-12/bai/x').loi.length > 0);

// Quy tắc bài đầu vào: đúng 1 kĩ năng => kĩ năng cần trước tạm vững; sai/chưa học => không tự coi vững
const mini = B.doc([
  'T-01 | A | toan-12/bai/a | - | TN | 1',
  'T-02 | B | toan-12/bai/b | T-01 | TN | 1',
  'T-03 | C | toan-12/bai/c | T-02 | TN | 1',
  'T-04 | D | toan-12/bai/d | T-03 | TN | 1',
  'T-05 | E | toan-12/bai/e | T-04 | TN | 1',
].join('\n')).ds;

const kq1 = B.chamDauVao(mini, [
  { ma: 'T-03', kq: 'dung' },
  { ma: 'T-05', kq: 'chua-hoc' },
]);
assert.ok(kq1.vung.includes('T-03'), 'T-03 phai vung');
assert.ok(kq1.vung.includes('T-01') && kq1.vung.includes('T-02'), 'can truoc cua T-03 phai tam vung');
assert.ok(kq1.hong.includes('T-05'), 'chua hoc phai hong');
assert.ok(!kq1.vung.includes('T-04'), 'sai/chua hoc T-05 thi T-04 khong duoc tu coi vung');
assert.ok(kq1.batDau.includes('T-04'), 'nen bat dau tu T-04 (can truoc gan nhat chua vung)');

// Sai tường minh một kĩ năng cần trước vẫn phải giữ là hổng dù kĩ năng sau làm đúng
const kq2 = B.chamDauVao(mini, [
  { ma: 'T-01', kq: 'sai' },
  { ma: 'T-02', kq: 'dung' },
]);
assert.ok(kq2.hong.includes('T-01'), 'T-01 da sai thi phai hong');
assert.ok(!kq2.vung.includes('T-01'));
assert.strictEqual(B.capNhatTrangThai, undefined, 'capNhatTrangThai khong dung nua phai bi go bo');
console.log('BAN_DO_NODE_OK', r.ds.length, u1.length);
"""
    res = subprocess.run(['node', '-e', code], cwd=GOC, capture_output=True, text=True, encoding='utf8')
    assert res.returncode == 0, res.stdout + res.stderr


def thu(p):
    test_ban_do_node()
    mo(p, '#hoc/dau-vao', '.dau-vao')
    expect(p.locator('.dv-phan')).to_have_count(4)
    bo_cuc(p)

    # Bỏ qua bài đầu vào vẫn học được từ kĩ năng Toán đầu tiên
    skip = p.locator('[data-dv-bo-qua]')
    expect(skip).to_be_visible()

    # Mở phần 1 (Toán gốc), xác nhận có 12 câu và đồng hồ 15:00
    p.locator('.dv-phan button').first.click()
    p.wait_for_selector('.dv-cau')
    expect(p.locator('.dv-cau')).to_have_count(12)
    expect(p.locator('[data-dv-gio]')).to_contain_text('15:00')

    # Chọn đáp án ĐÚNG của câu cuối cùng (để có kĩ năng đúng trực tiếp và kĩ năng cần trước tạm vững), bấm Chưa học câu 2
    ans_info = p.evaluate("""async () => {
      const chu = await Kho.layChu('du-lieu/dau-vao.txt');
      const dv = BanDo.docDauVao(chu);
      const q = dv.phan[0].cau[0];
      return { idx: 0, dung: q.dung, ma: q.ma };
    }""")
    p.locator('.dv-cau').nth(ans_info['idx']).locator('.opt-btn').nth(ans_info['dung']).click()
    p.locator('.dv-cau').nth(1).locator('[data-dv-chua-hoc]').click()
    expect(p.locator('.dv-cau').nth(1)).to_have_attribute('data-chua-hoc', '1')
    bo_cuc(p)

    p.goto(p.goc + '#lich-thi')
    p.wait_for_selector('.lt-dong')
    mo(p, '#hoc/dau-vao', '.dv-phan')
    p.locator('.dv-phan button').first.click()
    p.wait_for_selector('.dv-cau')
    expect(p.locator('.dv-cau').nth(0).locator('.opt-btn.selected')).to_have_count(1)
    expect(p.locator('.dv-cau').nth(1)).to_have_attribute('data-chua-hoc', '1')

    # Kiểm sao lưu giữ ontap.ki-nang và ontap.dau-vao
    saved = p.evaluate("""() => {
      const x = SaoLuu.goi(localStorage);
      return { dv: !!x.boSung['ontap.dau-vao'] && Object.keys(x.boSung['ontap.dau-vao']).length > 0 };
    }""")
    assert saved['dv'], saved

    # Nộp phần 1 => hiện 3 danh sách: Đã vững, Đang hổng, Nên bắt đầu từ đâu
    p.click('[data-dv-nop]')
    p.wait_for_selector('.dv-ket-qua')
    expect(p.locator('.dv-ket-qua')).to_contain_text('Đã vững')
    expect(p.locator('.dv-ket-qua')).to_contain_text('Đang hổng')
    expect(p.locator('.dv-ket-qua')).to_contain_text('Nên bắt đầu từ đâu')
    bo_cuc(p)

    # Xác nhận có lưu ontap.ki-nang sau khi nộp và kĩ năng đúng đầu vào được hẹn ôn sau 2 ngày + tamVung
    kn_info = p.evaluate("""(ma) => {
      const bang = SaoLuu.docBang('ontap.ki-nang');
      const d = new Date();
      const dauNay = +new Date(d.getFullYear(), d.getMonth(), d.getDate());
      const rec = bang[ma];
      return { n: Object.keys(bang).length, rec, hanOnDung: rec && rec.hanOn > dauNay };
    }""", ans_info['ma'])
    assert kn_info['n'] > 0, kn_info
    assert kn_info['rec'] and kn_info['rec'].get('hanOn', 0) > 0 and kn_info['hanOnDung'], f"Kĩ năng {ans_info['ma']} đúng đầu vào chưa được hẹn ôn sau 2 ngày: {kn_info}"
    assert kn_info['rec'].get('tamVung') is True, f"Kĩ năng {ans_info['ma']} đúng đầu vào phải ở trạng thái tamVung để còn hỏi lại: {kn_info}"
    return f"4 phần, {kn_info['n']} kĩ năng ghi nhận"
