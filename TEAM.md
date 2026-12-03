# Team

LAB 19 · Dataset từ environment của bạn. Nhóm 1–3 người · 105 phút trong buổi · nộp 12:45–13:00.

Hai phần: **environment** (task + verifier) và **dataset** (sinh → chấm → lọc). Nộp ba thứ: code, dataset, README một trang. Cách chấm: [RUBRIC.md](RUBRIC.md).

## Thông tin nhóm

- **Tên nhóm** `DuongVanCong`
- **Lớp** `L3A`
- **Nơi nộp** [Repository Lab 19](https://github.com/dcongdev/K5-L3A-Track3-DAY19-DuongVanCong-SyntheticDatasetLab)
- **Task** Tìm đường ngắn nhất trên lưới có vật cản.

## Thành viên

Họ tên đầy đủ và MSSV của mọi thành viên. Nhóm một người chỉ điền dòng 1; nhóm hai người để trống dòng 3.

Vai do nhóm tự chia theo hai phần của lab:

- **Environment:** task, `reset` / action / `step`, chỗ model làm việc.
- **Verifier:** code trả PASS hoặc FAIL kèm lý do, và một ca đã thử lừa verifier (kết quả, và cách vá nếu lách được).
- **Dataset và README:** số lượt sinh, số giữ, vài mẫu bị loại kèm lý do, giới hạn còn thiếu.

| STT | Họ và tên | MSSV | Vai |
| --: | --------- | ---- | --- |
|   1 | Dương Văn Công | 2A202603468 | Environment, verifier, dataset và README |
|   2 |           |      |     |
|   3 |           |      |     |

## Cá nhân

Mỗi thành viên tự viết một mục bên dưới (chép mẫu, đổi tiêu đề thành họ tên không dấu và MSSV, ví dụ `## NguyenVanAn-20241234`).

## DuongVanCong-2A202603468

### Phần việc phụ trách

- **Phần 1** Xây dựng [bộ sinh task](grid_tasks.py), [verifier](grid_verifier.py) và [các ca kiểm thử](test_grid_verifier.py).
- **Phần 2** Chạy model, chấm và lọc dữ liệu bằng [pipeline](run_dataset.py).

### Đóng góp cụ thể

Bộ sinh tạo bản đồ từ seed và dùng BFS để loại bản đồ vô nghiệm. Model trả về chuỗi bước `U`, `D`, `L`, `R` trong trường JSON `moves`. Verifier mô phỏng từng bước và chỉ chấp nhận đường hợp lệ, tới đích và có độ dài bằng khoảng cách ngắn nhất do BFS tính.

Các ca thử lách gồm gửi JSON có hai khóa `moves` và gửi đường tới đích nhưng dài hơn mức tối ưu. Verifier lần lượt trả `invalid_json` và `not_shortest`. Cả 4 bài test đều đạt, gồm 11 đầu ra bị từ chối đúng kỳ vọng.

Qwen2.5 0.5B chạy qua Ollama với temperature `0.7`, tối đa 80 token đầu ra và seed model theo số thứ tự lượt trên mỗi task. Trong 116 lượt đã chấm, giữ 33 lượt `PASS`, loại 83 lượt `FAIL` và có 0 lỗi gọi model.

| Đợt chạy | Seed bản đồ | Lượt | PASS | FAIL |
|---|---:|---:|---:|---:|
| Pilot `5×5`, prompt cơ bản | 0–4 | 10 | 0 | 10 |
| Pilot `3×3`, thêm ví dụ | 0–4 | 10 | 0 | 10 |
| Đợt `3×3`, ví dụ có giải thích | 5–24 | 60 | 0 | 60 |
| Đợt `2×2`, chọn giữa `RD` và `DR` | 25–36 | 36 | 33 | 3 |

Ở đợt `2×2`, JSON Schema giới hạn câu trả lời vào hai lựa chọn. Verifier vẫn kiểm đường trên bản đồ. Tỉ lệ đạt là 33/36 lượt (91,7%), tính bằng `PASS / (PASS + FAIL)`. Ba lượt bị loại ở task `grid-2-30` đều đi vào vật cản. Các mẫu giữ lại chỉ bao phủ hai bản đồ phân biệt và có lượt lặp.

Có sử dụng AI coding assistant để trao đổi cách tiếp cận, hỗ trợ triển khai và kiểm tra bài lab.

### Bằng chứng

[Dataset giữ lại](data/two-step/accepted.jsonl) và log từng đợt [pilot 5×5](data/pilot/attempts.jsonl), [pilot 3×3](data/pilot-small/attempts.jsonl), [đợt 3×3](data/main/attempts.jsonl), [đợt 2×2](data/two-step/attempts.jsonl). Chạy các lệnh sau từ thư mục gốc để kiểm thử verifier và tính lại số lượt đạt, bị loại từ log đã lưu.

```text
python grid_tasks.py --seed 19 --size 5
python -m unittest -v
python run_dataset.py recheck data/pilot/attempts.jsonl
python run_dataset.py recheck data/pilot-small/attempts.jsonl
python run_dataset.py recheck data/main/attempts.jsonl
python run_dataset.py recheck data/two-step/attempts.jsonl
```

Để chạy lại đợt `2×2`, dùng Ollama đang phục vụ tại cổng mặc định. Nếu dùng cổng khác, truyền địa chỉ qua `--url`.

```text
ollama pull qwen2.5:0.5b
python run_dataset.py run --model qwen2.5:0.5b --out data/reproduction --size 2 --start-seed 25 --tasks 12 --attempts 3
```
