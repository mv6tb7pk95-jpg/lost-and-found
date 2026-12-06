# 분실물 보관소 – GitHub 렌더링

Actions 탭에서 Run workflow를 누르면 GitHub 서버가 렌더링해서 Releases에 MP4를 올립니다.

- .github/workflows/render.yml : 렌더링 워크플로
- render/render_settings.py    : 1080x1920, 30fps, 엔진 설정
- episodes/ep00_test.py        : 테스트 장면 (3초, 그림자가 고개를 듦)

.blend 파일도 episodes/에 올려서 같은 방법으로 렌더링할 수 있습니다.
