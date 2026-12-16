"""Chỉ gọi API cho nhóm thiếu kết quả. Bảo lưu phản hồi lỗi."""
from sample import api,root
from evaluate import verify,validate

def collect(k):
    path=root/'raw'/(k+'.json')
    if path.exists():
        try:
            validate(k)
            return
        except (AssertionError,ValueError,AttributeError):
            backup=root/'failed'
            backup.mkdir(exist_ok=True)
            path.rename(backup/(k+'-'+str(api.time.time_ns())+'.json'))
    api.call(k)
    validate(k)

if __name__=='__main__':
    verify()
    with api.ThreadPoolExecutor(3) as pool:
        list(pool.map(collect,api.groups))
