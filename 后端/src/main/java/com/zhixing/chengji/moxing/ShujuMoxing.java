package com.zhixing.chengji.moxing;

import jakarta.validation.Valid;
import jakarta.validation.constraints.DecimalMax;
import jakarta.validation.constraints.DecimalMin;
import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotEmpty;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.util.List;

/**
 * Domain rows, validated requests and API views.
 * Keeping them together makes the data contract of this course project easy to review.
 */
public final class ShujuMoxing {
    private ShujuMoxing() {
    }

    // ------------------------------------------------------------------ DB rows
    public record User(Long id, String username, String passwordHash, String displayName, String role, String status,
                       Long studentId, Long teacherId, LocalDateTime lastLoginAt, LocalDateTime createdAt) {
    }

    public record Major(Long id, String code, String name, String degree, Integer duration, String status,
                        LocalDateTime createdAt) {
    }

    public record ClassGroup(Long id, String code, String name, Long majorId, Integer gradeYear, String counselor,
                             String status, LocalDateTime createdAt) {
    }

    public record Student(Long id, String studentNo, String name, String gender, Long majorId, Long classId,
                          String phone, String email, String status, LocalDateTime createdAt) {
    }

    public record Teacher(Long id, String teacherNo, String name, String gender, String title, String department,
                          String email, String phone, String status, LocalDateTime createdAt) {
    }

    public record Course(Long id, String code, String name, String category, BigDecimal credits, Integer hours,
                         String assessmentType, String department, Integer usualWeight, Integer midtermWeight,
                         Integer finalWeight, String status, String description, LocalDateTime createdAt) {
    }

    public record Semester(Long id, String code, String name, String academicYear, Integer term, LocalDate startDate,
                           LocalDate endDate, Boolean current, String status) {
    }

    public record TeachingClass(Long id, String code, Long semesterId, Long courseId, Long teacherId, Long classId,
                                Integer capacity, Integer weekday, Integer startSection, Integer endSection,
                                String weeks, String classroom, String gradeStatus, LocalDateTime submittedAt,
                                LocalDateTime publishedAt, String reviewRemark, Long createdBy, LocalDateTime createdAt) {
    }

    public record Grade(Long id, Long teachingClassId, Long studentId, BigDecimal usualScore, BigDecimal midtermScore,
                        BigDecimal finalScore, BigDecimal totalScore, BigDecimal gradePoint, String letterGrade,
                        String remark, Long updatedBy, LocalDateTime updatedAt) {
    }

    // ------------------------------------------------------------------ requests
    public record LoginRequest(@NotBlank(message = "请输入用户名") String username,
                               @NotBlank(message = "请输入密码") String password) {
    }

    public record ChangePasswordRequest(@NotBlank(message = "请输入原密码") String oldPassword,
                                        @NotBlank(message = "请输入新密码")
                                        @Size(min = 8, max = 64, message = "新密码长度需为 8-64 位") String newPassword) {
    }

    public record MajorRequest(@NotBlank(message = "专业代码不能为空") @Size(max = 20) String code,
                               @NotBlank(message = "专业名称不能为空") @Size(max = 60) String name,
                               @NotBlank(message = "授予学位不能为空") @Size(max = 20) String degree,
                               @NotNull(message = "学制不能为空") @Min(2) @Max(8) Integer duration) {
    }

    public record ClassRequest(@NotBlank(message = "班级代码不能为空") @Size(max = 24) String code,
                               @NotBlank(message = "班级名称不能为空") @Size(max = 80) String name,
                               @NotNull(message = "请选择专业") Long majorId,
                               @NotNull(message = "请输入年级") @Min(2000) @Max(2100) Integer gradeYear,
                               @Size(max = 40) String counselor) {
    }

    public record StudentRequest(@NotBlank(message = "学号不能为空") @Size(max = 24) String studentNo,
                                 @NotBlank(message = "姓名不能为空") @Size(max = 40) String name,
                                 @NotBlank(message = "请选择性别") String gender,
                                 @NotNull(message = "请选择专业") Long majorId,
                                 @NotNull(message = "请选择班级") Long classId,
                                 @Size(max = 24) String phone,
                                 @Email(message = "邮箱格式不正确") @Size(max = 100) String email,
                                 @NotBlank(message = "请选择学籍状态") String status) {
    }

    public record TeacherRequest(@NotBlank(message = "工号不能为空") @Size(max = 24) String teacherNo,
                                 @NotBlank(message = "姓名不能为空") @Size(max = 40) String name,
                                 @NotBlank(message = "请选择性别") String gender,
                                 @NotBlank(message = "职称不能为空") @Size(max = 24) String title,
                                 @NotBlank(message = "所属院系不能为空") @Size(max = 60) String department,
                                 @Email(message = "邮箱格式不正确") @Size(max = 100) String email,
                                 @Size(max = 24) String phone,
                                 @NotBlank(message = "请选择状态") String status) {
    }

    public record CourseRequest(@NotBlank(message = "课程代码不能为空") @Size(max = 24) String code,
                                @NotBlank(message = "课程名称不能为空") @Size(max = 80) String name,
                                @NotBlank(message = "请选择课程类别") String category,
                                @NotNull(message = "学分不能为空") @DecimalMin("0.5") @DecimalMax("20.0") BigDecimal credits,
                                @NotNull(message = "学时不能为空") @Min(8) @Max(200) Integer hours,
                                @NotBlank(message = "请选择考核方式") String assessmentType,
                                @NotBlank(message = "开课院系不能为空") @Size(max = 60) String department,
                                @NotNull(message = "平时成绩比例不能为空") @Min(0) @Max(100) Integer usualWeight,
                                @NotNull(message = "期中成绩比例不能为空") @Min(0) @Max(100) Integer midtermWeight,
                                @NotNull(message = "期末成绩比例不能为空") @Min(0) @Max(100) Integer finalWeight,
                                @Size(max = 300) String description) {
    }

    public record SemesterRequest(@NotBlank(message = "学期代码不能为空") @Size(max = 24) String code,
                                  @NotBlank(message = "学期名称不能为空") @Size(max = 80) String name,
                                  @NotBlank(message = "学年不能为空") @Size(max = 16) String academicYear,
                                  @NotNull(message = "请选择学期") @Min(1) @Max(2) Integer term,
                                  @NotNull(message = "请选择开始日期") LocalDate startDate,
                                  @NotNull(message = "请选择结束日期") LocalDate endDate,
                                  @NotBlank(message = "请选择学期状态") String status) {
    }

    public record TeachingClassRequest(@NotNull(message = "请选择学期") Long semesterId,
                                       @NotNull(message = "请选择课程") Long courseId,
                                       @NotNull(message = "请选择授课教师") Long teacherId,
                                       @NotNull(message = "请选择行政班") Long classId,
                                       @NotNull(message = "请输入容量") @Min(1) @Max(300) Integer capacity,
                                       @NotNull(message = "请选择星期") @Min(1) @Max(7) Integer weekday,
                                       @NotNull(message = "请输入起始节次") @Min(1) @Max(14) Integer startSection,
                                       @NotNull(message = "请输入结束节次") @Min(1) @Max(14) Integer endSection,
                                       @NotBlank(message = "请输入上课周次") @Size(max = 30) String weeks,
                                       @NotBlank(message = "请输入上课地点") @Size(max = 60) String classroom) {
    }

    public record GradeEntry(@NotNull(message = "成绩记录 ID 不能为空") Long gradeId,
                             @DecimalMin(value = "0", message = "成绩不能小于 0")
                             @DecimalMax(value = "100", message = "成绩不能大于 100") BigDecimal usualScore,
                             @DecimalMin(value = "0", message = "成绩不能小于 0")
                             @DecimalMax(value = "100", message = "成绩不能大于 100") BigDecimal midtermScore,
                             @DecimalMin(value = "0", message = "成绩不能小于 0")
                             @DecimalMax(value = "100", message = "成绩不能大于 100") BigDecimal finalScore,
                             @Size(max = 200, message = "备注不能超过 200 字") String remark) {
    }

    public record SaveGradesRequest(@NotEmpty(message = "成绩列表不能为空")
                                    List<@Valid GradeEntry> entries) {
    }

    public record ReviewRequest(@NotBlank(message = "请选择审核结果") String decision,
                                @Size(max = 300, message = "审核意见不能超过 300 字") String remark) {
    }

    public record ReopenRequest(@NotBlank(message = "撤回原因不能为空")
                                @Size(max = 300, message = "撤回原因不能超过 300 字") String remark) {
    }

    public record StatusRequest(@NotBlank(message = "状态不能为空") String status) {
    }

    public record CreateStaffRequest(@NotBlank(message = "账号不能为空") @Size(max = 40) String username,
                                     @NotBlank(message = "姓名不能为空") @Size(max = 40) String displayName,
                                     @NotBlank(message = "请选择角色") String role) {
    }

    public record ResetPasswordRequest() {
    }

    // ------------------------------------------------------------------ views
    public record UserProfile(Long id, String username, String displayName, String role, Long studentId,
                              Long teacherId, String linkedNo, String linkedName) {
    }

    public record LoginResponse(String token, UserProfile profile) {
    }

    public record MajorView(Long id, String code, String name, String degree, Integer duration, String status,
                            long classCount, long studentCount, LocalDateTime createdAt) {
    }

    public record ClassView(Long id, String code, String name, Long majorId, String majorName, Integer gradeYear,
                            String counselor, String status, long studentCount) {
    }

    public record StudentView(Long id, String studentNo, String name, String gender, Long majorId, String majorName,
                              Long classId, String className, Integer gradeYear, String phone, String email,
                              String status, LocalDateTime createdAt) {
    }

    public record TeacherView(Long id, String teacherNo, String name, String gender, String title, String department,
                              String email, String phone, String status, LocalDateTime createdAt) {
    }

    public record CourseView(Long id, String code, String name, String category, BigDecimal credits, Integer hours,
                             String assessmentType, String department, Integer usualWeight, Integer midtermWeight,
                             Integer finalWeight, String status, String description, LocalDateTime createdAt) {
    }

    public record SemesterView(Long id, String code, String name, String academicYear, Integer term,
                               LocalDate startDate, LocalDate endDate, Boolean current, String status,
                               long offeringCount) {
    }

    public record TeachingClassView(Long id, String code, Long semesterId, String semesterName, String semesterCode,
                                    Long courseId, String courseCode, String courseName, String courseCategory,
                                    BigDecimal credits, String assessmentType, Integer usualWeight,
                                    Integer midtermWeight, Integer finalWeight, Long teacherId, String teacherName,
                                    String teacherNo, Long classId, String className, String classCode, Long majorId,
                                    String majorName, Integer capacity, Integer weekday, Integer startSection,
                                    Integer endSection, String weeks, String classroom, String gradeStatus,
                                    LocalDateTime submittedAt, LocalDateTime publishedAt, String reviewRemark,
                                    int enrolledCount, int enteredCount, Long createdBy, LocalDateTime createdAt) {
    }

    public record GradeRowView(Long id, Long studentId, String studentNo, String studentName, BigDecimal usualScore,
                               BigDecimal midtermScore, BigDecimal finalScore, BigDecimal totalScore,
                               BigDecimal gradePoint, String letterGrade, String remark, LocalDateTime updatedAt,
                               LocalDateTime submittedAt) {
    }

    public record GradeSheetView(TeachingClassView info, List<GradeRowView> rows) {
    }

    public record MyGradeView(Long id, Long teachingClassId, String courseCode, String courseName, String category,
                              BigDecimal credits, String teacherName, Long semesterId, String semesterCode,
                              String semesterName, BigDecimal usualScore, BigDecimal midtermScore,
                              BigDecimal finalScore, BigDecimal totalScore, BigDecimal gradePoint,
                              String letterGrade, String remark, LocalDateTime publishedAt, Integer usualWeight,
                              Integer midtermWeight, Integer finalWeight) {
    }

    public record TranscriptSemester(Long semesterId, String semesterCode, String semesterName, BigDecimal gpa,
                                     BigDecimal averageScore, BigDecimal earnedCredits, BigDecimal attemptedCredits,
                                     int courseCount, int failedCourses, List<MyGradeView> grades) {
    }

    public record TranscriptView(Long studentId, String studentNo, String studentName, String majorName,
                                 String className, Integer gradeYear, BigDecimal gpa, BigDecimal averageScore,
                                 BigDecimal earnedCredits, BigDecimal attemptedCredits, int courseCount,
                                 int passedCourses, int failedCourses, List<TranscriptSemester> semesters) {
    }

    public record UserView(Long id, String username, String displayName, String role, String status, Long studentId,
                           Long teacherId, LocalDateTime lastLoginAt, LocalDateTime createdAt) {
    }

    public record ResetPasswordView(String temporaryPassword) {
    }

    public record CreateStaffResult(UserView user, String temporaryPassword) {
    }

    public record LogView(Long id, Long userId, String username, String role, String module, String action,
                          String detail, String ip, LocalDateTime createdAt) {
    }

    public record GradeFact(Long gradeId, Long teachingClassId, Long studentId, Long semesterId, Long courseId,
                            Long classId, Long teacherId, BigDecimal totalScore, BigDecimal gradePoint,
                            BigDecimal credits) {
    }

    public record DistributionItem(String label, int count, BigDecimal ratio) {
    }

    public record CourseStat(Long teachingClassId, String courseName, String className, String teacherName,
                             BigDecimal averageScore, BigDecimal highestScore, BigDecimal lowestScore,
                             BigDecimal passRate, BigDecimal excellentRate, int count, int failedCount) {
    }

    public record ClassStat(Long classId, String className, String majorName, BigDecimal averageScore,
                            BigDecimal passRate, int count, int failedCount) {
    }

    public record TrendItem(Long semesterId, String semesterName, String semesterCode, BigDecimal averageScore,
                            BigDecimal passRate, int count) {
    }

    public record AtRiskStudent(Long studentId, String studentNo, String studentName, String className,
                                String majorName, int failedCourses, BigDecimal gpa, BigDecimal averageScore) {
    }

    public record AnalyticsView(Long semesterId, String semesterName, int publishedClassCount, int gradedCount,
                                BigDecimal averageScore, BigDecimal passRate, BigDecimal excellentRate,
                                int failedCount, List<DistributionItem> distribution, List<CourseStat> courseStats,
                                List<ClassStat> classStats, List<TrendItem> trend,
                                List<AtRiskStudent> atRiskStudents) {
    }
}
