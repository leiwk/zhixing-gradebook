export const ROLE_LABELS: Record<string, string> = {
  ADMIN: '系统管理员',
  ACADEMIC: '教务人员',
  TEACHER: '授课教师',
  STUDENT: '学生',
}

export const ROLE_SHORT: Record<string, string> = {
  ADMIN: '管理员',
  ACADEMIC: '教务',
  TEACHER: '教师',
  STUDENT: '学生',
}

export const GRADE_STATUS: Record<string, { label: string; tone: string; description: string }> = {
  DRAFT: { label: '草稿', tone: 'amber', description: '教师录入中，可修改' },
  SUBMITTED: { label: '待审核', tone: 'blue', description: '已提交，等待教务审核' },
  PUBLISHED: { label: '已发布', tone: 'green', description: '审核通过，学生可见' },
}

export const CATEGORY_LABELS: Record<string, string> = {
  PUBLIC_REQUIRED: '公共必修',
  BASIC: '学科基础',
  CORE: '专业核心',
  ELECTIVE: '专业选修',
  PRACTICE: '实践教学',
}

export const CATEGORY_OPTIONS = Object.entries(CATEGORY_LABELS).map(([value, label]) => ({ value, label }))
export const ASSESSMENT_LABELS: Record<string, string> = { EXAM: '考试', CHECK: '考查' }
export const ASSESSMENT_OPTIONS = Object.entries(ASSESSMENT_LABELS).map(([value, label]) => ({ value, label }))
export const SEMESTER_STATUS: Record<string, { label: string; tone: string }> = {
  PLANNED: { label: '未开始', tone: 'gray' },
  ACTIVE: { label: '进行中', tone: 'green' },
  FINISHED: { label: '已结束', tone: 'slate' },
}
export const STUDENT_STATUS: Record<string, { label: string; tone: string }> = {
  ACTIVE: { label: '在籍', tone: 'green' },
  SUSPENDED: { label: '休学', tone: 'amber' },
  GRADUATED: { label: '已毕业', tone: 'slate' },
}
export const TEACHER_STATUS: Record<string, { label: string; tone: string }> = {
  ACTIVE: { label: '在岗', tone: 'green' },
  INACTIVE: { label: '停用', tone: 'gray' },
}
export const USER_STATUS: Record<string, { label: string; tone: string }> = {
  ACTIVE: { label: '正常', tone: 'green' },
  DISABLED: { label: '已停用', tone: 'red' },
}
export const WEEKDAY_NAMES = ['', '周一', '周二', '周三', '周四', '周五', '周六', '周日']
export const WEEKDAY_OPTIONS = [1, 2, 3, 4, 5].map((value) => ({ value, label: WEEKDAY_NAMES[value] }))
export const PERIOD_OPTIONS = Array.from({ length: 14 }, (_, i) => i + 1)
export const DEGREE_OPTIONS = ['工学', '理学', '管理学', '经济学', '文学', '法学']
export const TITLE_OPTIONS = ['教授', '副教授', '讲师', '助教']
export const ACTION_LABELS: Record<string, string> = {
  LOGIN: '登录系统',
  CHANGE_PASSWORD: '修改密码',
  CREATE_MAJOR: '新增专业',
  UPDATE_MAJOR: '修改专业',
  DELETE_MAJOR: '删除专业',
  CREATE_CLASS: '新增班级',
  UPDATE_CLASS: '修改班级',
  DELETE_CLASS: '删除班级',
  CREATE_STUDENT: '新增学生',
  UPDATE_STUDENT: '修改学生',
  DELETE_STUDENT: '删除学生',
  CREATE_TEACHER: '新增教师',
  UPDATE_TEACHER: '修改教师',
  DELETE_TEACHER: '删除教师',
  CREATE_COURSE: '新增课程',
  UPDATE_COURSE: '修改课程',
  DELETE_COURSE: '删除课程',
  CREATE_SEMESTER: '新增学期',
  UPDATE_SEMESTER: '修改学期',
  DELETE_SEMESTER: '删除学期',
  SET_CURRENT_SEMESTER: '设置当前学期',
  CREATE_OFFERING: '新增教学班',
  UPDATE_OFFERING: '调整排课',
  DELETE_OFFERING: '删除教学班',
  SAVE_GRADES: '保存成绩草稿',
  SUBMIT_STUDENT_GRADE: '提交学生成绩',
  SUBMIT_GRADES: '提交成绩',
  REVIEW_APPROVE: '审核并发布成绩',
  REVIEW_RETURN: '退回成绩',
  REOPEN_GRADES: '撤回已发布成绩',
  CREATE_STAFF: '新增管理账号',
  UPDATE_USER_STATUS: '调整账号状态',
  RESET_PASSWORD: '重置密码',
}
export const LOG_MODULES = ['认证', '教学班', '成绩管理', '基础数据', '系统管理']

export function gradeTone(score: number | null | undefined): string {
  if (score == null) return 'gray'
  if (score >= 90) return 'green'
  if (score >= 80) return 'teal'
  if (score >= 70) return 'blue'
  if (score >= 60) return 'amber'
  return 'red'
}
