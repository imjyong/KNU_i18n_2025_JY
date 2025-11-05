project = 'temp_project'
master_doc = 'index'

# 최소 Sphinx extension만 사용
extensions = []

# gettext 관련 설정
locale_dirs = ['locale/']  # .pot 생성 경로
gettext_compact = False

# unknown role 경고 무시
suppress_warnings = ['misc.interpreted']
