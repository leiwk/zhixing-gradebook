export type Role = 'ADMIN' | 'ACADEMIC' | 'TEACHER' | 'STUDENT'

export interface UserProfile {
  id: number
  username: string
  displayName: string
  role: Role
  studentId: number | null
  teacherId: number | null
  linkedNo: string | null
  linkedName: string | null
}

export interface LoginResponse {
  token: string
  profile: UserProfile
}

export interface PageResult<T> {
  items: T[]
  total: number
  page: number
  size: number
}

export interface UserView {
  id: number
  username: string
  displayName: string
  role: Role
  status: 'ACTIVE' | 'DISABLED'
  studentId: number | null
  teacherId: number | null
  lastLoginAt: string | null
  createdAt: string
}

export interface Major {
  id: number
  code: string
  name: string
  degree: string
  duration: number
  status: string
  classCount: number
  studentCount: number
  createdAt: string
}

export interface ClassGroup {
  id: number
  code: string
  name: string
  majorId: number
  majorName: string
  gradeYear: number
  counselor: string | null
  status: string
  studentCount: number
}

export interface Student {
  id: number
  studentNo: string
  name: string
  gender: string
  majorId: number
  majorName: string
  classId: number
  className: string
  gradeYear: number | null
  phone: string | null
  email: string | null
  status: string
  createdAt: string
}

export interface Teacher {
  id: number
  teacherNo: string
  name: string
  gender: string
  title: string
  department: string
  email: string | null
  phone: string | null
  status: string
  createdAt: string
}

export interface Course {
  id: number
  code: string
  name: string
  category: string
  credits: number
  hours: number
  assessmentType: string
  department: string
  usualWeight: number
  midtermWeight: number
  finalWeight: number
  status: string
  description: string | null
  createdAt: string
}

export interface Semester {
  id: number
  code: string
  name: string
  academicYear: string
  term: number
  startDate: string
  endDate: string
  current: boolean
  status: string
  offeringCount: number
}

export interface SemesterOption {
  id: number
  code: string
  name: string
  current: boolean
  status: string
  offeringCount: number
  startDate: string
  endDate: string
}

export interface TeachingClass {
  id: number
  code: string
  semesterId: number
  semesterName: string
  semesterCode: string
  courseId: number
  courseCode: string
  courseName: string
  courseCategory: string
  credits: number
  assessmentType: string
  usualWeight: number
  midtermWeight: number
  finalWeight: number
  teacherId: number
  teacherName: string
  teacherNo: string
  classId: number
  className: string
  classCode: string
  majorId: number
  majorName: string
  capacity: number
  weekday: number
  startSection: number
  endSection: number
  weeks: string
  classroom: string
  gradeStatus: 'DRAFT' | 'SUBMITTED' | 'PUBLISHED'
  submittedAt: string | null
  publishedAt: string | null
  reviewRemark: string | null
  enrolledCount: number
  enteredCount: number
  createdBy: number | null
  createdAt: string
}

export interface GradeRow {
  id: number
  studentId: number
  studentNo: string
  studentName: string
  usualScore: number | null
  midtermScore: number | null
  finalScore: number | null
  totalScore: number | null
  gradePoint: number | null
  letterGrade: string | null
  remark: string | null
  updatedAt: string | null
  submittedAt: string | null
}

export interface GradeSheet {
  info: TeachingClass
  rows: GradeRow[]
}

export interface MyGrade {
  id: number
  teachingClassId: number
  courseCode: string
  courseName: string
  category: string
  credits: number
  teacherName: string
  semesterId: number
  semesterCode: string
  semesterName: string
  usualScore: number | null
  midtermScore: number | null
  finalScore: number | null
  totalScore: number
  gradePoint: number
  letterGrade: string
  remark: string | null
  publishedAt: string | null
  usualWeight: number
  midtermWeight: number
  finalWeight: number
}

export interface TranscriptSemester {
  semesterId: number
  semesterCode: string
  semesterName: string
  gpa: number
  averageScore: number
  earnedCredits: number
  attemptedCredits: number
  courseCount: number
  failedCourses: number
  grades: MyGrade[]
}

export interface Transcript {
  studentId: number
  studentNo: string
  studentName: string
  majorName: string
  className: string
  gradeYear: number | null
  gpa: number
  averageScore: number
  earnedCredits: number
  attemptedCredits: number
  courseCount: number
  passedCourses: number
  failedCourses: number
  semesters: TranscriptSemester[]
}

export interface GradeFact {
  gradeId: number
  teachingClassId: number
  studentId: number
  semesterId: number
  courseId: number
  classId: number
  teacherId: number
  totalScore: number
  gradePoint: number
  credits: number
}

export interface DistributionItem {
  label: string
  count: number
  ratio: number
}

export interface CourseStat {
  teachingClassId: number
  courseName: string
  className: string
  teacherName: string
  averageScore: number
  highestScore: number
  lowestScore: number
  passRate: number
  excellentRate: number
  count: number
  failedCount: number
}

export interface ClassStat {
  classId: number
  className: string
  majorName: string
  averageScore: number
  passRate: number
  count: number
  failedCount: number
}

export interface TrendItem {
  semesterId: number
  semesterName: string
  semesterCode: string
  averageScore: number
  passRate: number
  count: number
}

export interface AtRiskStudent {
  studentId: number
  studentNo: string
  studentName: string
  className: string
  majorName: string
  failedCourses: number
  gpa: number
  averageScore: number
}

export interface Analytics {
  semesterId: number
  semesterName: string
  publishedClassCount: number
  gradedCount: number
  averageScore: number
  passRate: number
  excellentRate: number
  failedCount: number
  distribution: DistributionItem[]
  courseStats: CourseStat[]
  classStats: ClassStat[]
  trend: TrendItem[]
  atRiskStudents: AtRiskStudent[]
}

export interface LogItem {
  id: number
  userId: number | null
  username: string | null
  role: string | null
  module: string
  action: string
  detail: string
  ip: string | null
  createdAt: string
}

export interface CreateStaffResult {
  user: UserView
  temporaryPassword: string
}

export interface ResetPasswordView {
  temporaryPassword: string
}

export interface StudentInfo {
  studentNo: string
  studentName: string
  className: string
  majorName: string
  gradeYear: number | null
}

export interface DashboardStats {
  [key: string]: number | string | null | undefined
  majors?: number
  classes?: number
  students?: number
  teachers?: number
  courses?: number
  currentOfferings?: number
  draftCount?: number
  submittedCount?: number
  publishedCount?: number
  pendingReview?: number
  averageScore?: number
  passRate?: number
  myClasses?: number
  studentCount?: number
  pendingInput?: number
  gpa?: number
  earnedCredits?: number
  attemptedCredits?: number
  courseCount?: number
  failedCourses?: number
  passedCourses?: number
  currentCourseCount?: number
  publishedCurrentCount?: number
}

export interface DashboardData {
  role: Role
  currentSemester: Semester | null
  stats: DashboardStats
  distribution?: DistributionItem[]
  pendingClasses?: TeachingClass[]
  recentLogs?: LogItem[]
  classes?: TeachingClass[]
  recentGrades?: MyGrade[]
  schedule?: TeachingClass[]
  studentInfo?: StudentInfo
  warnings?: string[]
  gradeStatusCounts?: Record<string, number>
}
