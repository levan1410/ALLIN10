"""Một tệp duy nhất bao gồm cả các khóa cũ và các khóa sau nâng cấp."""
from chay import mo,bo_cuc
from test_00_cu import sao_luu


def thu(p):
    mo(p,'','[href="#hoc/tuan"]')
    cac = p.evaluate("""()=>{
      const t=Date.now(),ma='toan-12',bai=ma+'/nen/1',ngay=DongHoHoc.maNgay(new Date());
      const duLieu={
        'diem': {ma,ngay,diem:Math.random()*10},
        'luyen-lai':{dung:true},'ghi-chu':{bai,ma,ten:'Bài',chu:'Học',tu:0,trich:''},
        'the':{thuoc:false},'nhanh':{chon:[0,2,-1],de:'[]'},'sai-nhanh':{v:2,de:'[]'},
        'video':{bai,ten:'Mẫu',url:'https://youtu.be/'+'x'.repeat(11),tu:1,den:2,ghi:[{t:1,chu:'Mốc'}]},
        'lop':{ten:'Mẫu',thuTu:1,url:'https://example.org/'},'ngay-hoc':{hoc:true},
        'dong-ho':{nghi:false,den:0,con:720000},'ke-hoach':{mon:ma,phut:30,nghi:[0]},
        'on-lai':{bac:1,hoc:t,goc:t},
        'ki-nang':{dat:true,lichSu:[1,1,1,1,0],onMoc:1,hanOn:t+86400000,truotLien:0,tamVung:false,hong:false,nguon:'hoc'},
        'dau-vao':{chon:{'0':1,'1':'chua-hoc'},conLai:800,daNop:false}
      };
      for(const [k,v] of Object.entries(duLieu))
        if(!SaoLuu.ghiBang('ontap.'+k,k==='ngay-hoc'?ngay:k==='dau-vao'?'phan-0':k==='ki-nang'?'T-01':bai,v))throw Error(k);
      localStorage.setItem('ontap.mon.'+ma,JSON.stringify({hoc:{b:t},nen:{hoc:{n:t}}}));
      localStorage.setItem('ontap.nen','dark');
      localStorage.setItem('ontap.che-cong-thuc','1');
      localStorage.setItem('ontap.lich-thi',JSON.stringify({viec:{'a':t}}));
      return Object.keys(duLieu).map(k=>'ontap.'+k);
    }""")
    ban=sao_luu(p)
    # File luôn ghi kèm lần sao lưu này.
    assert sorted(ban['boSung'])==sorted([*cac,'ontap.sao-luu'])
    bo_cuc(p)
    return f'{len(cac)} khóa mới và dữ liệu cũ'
