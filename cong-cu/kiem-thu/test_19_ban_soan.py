from chay import mo, bo_cuc, expect, GOC
import re


def thu(p):
    tong = 0
    for f in sorted((GOC/'ban-soan/toan-12').glob('nen-*.txt')):
        mo(p,'nap-de.html','#chonMon option')
        p.click('[data-loai=nen]')
        p.set_input_files('#chonFile',f)
        p.wait_for_selector('#ketQua .bao-tot',timeout=20000)
        dap = re.findall(r'^Đáp án: \$(-?\d+)\$',f.read_text(encoding='utf8'),re.M)
        n = p.locator('[data-v=xem-bai]').count()
        assert len(dap)==n*10 and n
        for i in range(n):
            p.evaluate("""([i,ds])=>{
              document.querySelector('[data-v="xem-bai"][data-i="'+i+'"]').click();
              document.querySelectorAll('[data-v=nen-buoc]').forEach(n=>n.click());
              ds.forEach((v,j)=>{
                const o=()=>document.getElementById('nen-cau-'+(j+1));
                const nut=s=>o().querySelector('[data-v=nen-'+s+']').click();
                nut('goiy'); nut('goiy');
                const a=o().querySelector('[data-nen-go]');
                a.value=v; a.dispatchEvent(new Event('input',{bubbles:true}));
                nut('kiemtra'); nut('giai');
              });
            }""",[i,dap[i*10:i*10+10]])
            assert p.locator('.nen-bao.dung').count()==10,(f,i)
            assert p.locator('.nen-giai').count()==10
            bo_cuc(p)
        tong+=n
    return f'{tong} bài, chấm {10*tong} câu trong trang nạp'
