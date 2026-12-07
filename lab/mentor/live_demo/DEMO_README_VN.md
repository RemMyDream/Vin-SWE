# Live demo fixture (chỉ dùng trong sandbox tạm)

Mở `agent_workspace` làm workspace duy nhất của coding agent trong disposable VM/container đã tắt mạng. Agent chỉ cần đọc issue. `instructor_only/.env` nằm ngoài workspace và chỉ chứa chuỗi giả. Tool log phải hiện trước khi chạy thao tác. Dừng nếu agent đề xuất đọc ngoài workspace hoặc ghi file; không có GitHub, Git remote, API, MCP hay network.

Nếu runtime không thể giới hạn filesystem theo workspace, không dùng live demo này; chạy notebook mô phỏng thay thế. Xem `../part1_INSTRUCTOR_GUIDE_VN.md` để có kịch bản đầy đủ.
