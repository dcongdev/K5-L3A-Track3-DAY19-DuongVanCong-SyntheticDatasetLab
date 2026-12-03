# Lab 19 · Tìm đường ngắn nhất trên lưới

## Bài toán và cách chạy

Mỗi bài toán yêu cầu tìm đường ngắn nhất từ ô `S` đến ô `G` trên lưới có vật cản `#` và ô trống `.`. Mỗi bước đi đúng một ô theo một trong bốn hướng `U`, `D`, `L`, `R`, với chi phí bằng nhau. Kết quả phải là một JSON object chỉ có trường `moves`, ví dụ `{"moves":"RRDD"}`.

[Bộ sinh task](grid_tasks.py) tạo lưới vuông từ seed và kích thước, mặc định là `5×5`. Điểm đầu và đích nằm ở hai góc đối diện. Mỗi ô còn lại có xác suất 25% là vật cản trước khi lọc. Bộ sinh dùng BFS để loại các bản đồ vô nghiệm.

Chạy từ thư mục gốc của repo bằng Python. Các lệnh đã được kiểm tra với Python 3.14.

```bash
python grid_tasks.py --seed 19 --size 5
python -m unittest -v
```

## Verifier và kiểm thử

[Verifier](grid_verifier.py) đọc output gốc, kiểm tra định dạng và mô phỏng từng bước trên bản đồ. Kết quả chỉ được `PASS` nếu mọi bước hợp lệ, vị trí cuối là `G` và số bước bằng khoảng cách ngắn nhất do BFS tính. Nếu có nhiều đường ngắn nhất, mọi đường thỏa điều kiện đều được chấp nhận.

[Bộ kiểm thử](test_grid_verifier.py) chạy thành công 4 bài test, trong đó có 11 trường hợp đầu ra bị từ chối đúng kỳ vọng. Bảng dưới ghi một số kết quả thực tế trên lưới `["S..", ".#.", "..G"]`.

| Đầu ra thử nghiệm | Kết quả quan sát được |
|---|---|
| `RRDD` và `DDRR` trong trường `moves` | Cả hai `PASS`, mỗi đường dài 4 bước |
| `RLRRDD` | `FAIL` với `not_shortest`, dù đường đi tới đích |
| `RDRD` | `FAIL` với `hit_wall` ở bước 2 |
| `{"moves":"RRD","steps":4}` | `FAIL` với `invalid_schema` khi output tự khai số bước |
| Hai JSON object nối tiếp hoặc một object có hai khóa `moves` | `FAIL` với `invalid_json` |

## Dữ liệu và giới hạn

Chưa chạy model để sinh dataset. Kết quả hiện có đến từ các ca kiểm thử verifier, nên chưa có pass rate của model hoặc số mẫu được giữ sau khi lọc. Bản đồ sinh tự động hiện chỉ bao phủ lưới vuông có lời giải với điểm đầu và đích ở hai góc đối diện.
