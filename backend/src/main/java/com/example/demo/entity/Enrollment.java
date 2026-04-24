package com.example.demo.entity;

import jakarta.persistence.*;
import java.util.ArrayList;
import java.util.List;

@Entity
@Table(name = "enrollments")
public class Enrollment {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne
    @JoinColumn(name = "user_id", nullable = false)
    private User user;

    @ManyToOne
    @JoinColumn(name = "course_id", nullable = false)
    private Course course;

    @Column(nullable = false)
    private Integer progress = 0; // 0 to 100

    @ElementCollection
    @CollectionTable(name = "completed_modules", joinColumns = @JoinColumn(name = "enrollment_id"))
    @Column(name = "module_id")
    private List<Long> completedModuleIds = new ArrayList<>();

    public Enrollment() {}

    public Long getId() { return id; }
    public void setId(Long id) { this.id = id; }
    public User getUser() { return user; }
    public void setUser(User user) { this.user = user; }
    public Course getCourse() { return course; }
    public void setCourse(Course course) { this.course = course; }
    public Integer getProgress() { return progress; }
    public void setProgress(Integer progress) { this.progress = progress; }
    public List<Long> getCompletedModuleIds() { return completedModuleIds; }
    public void setCompletedModuleIds(List<Long> completedModuleIds) { this.completedModuleIds = completedModuleIds; }
}
