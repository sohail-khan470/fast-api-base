
DELETE FROM users;
DELETE FROM roles;

-- 2. INSERT the Roles
INSERT INTO roles (role_name, description, is_deleted) VALUES 
('system_administrator', 'Full system-wide technical and user management', false),
('superuser', 'HR Manager level access to all recruitment data', false),
('recruiter', 'Standard access for creating ads and managing candidates', false),
('candidate', 'External access for job seekers', false);

-- 3. INSERT Users with REAL bcrypt hashes (password: admin123)
INSERT INTO users (email, first_name, last_name, role_id, is_active, password_hash)
VALUES 
(
    'admin@recruitflow.se', 'System', 'Admin', 
    (SELECT role_id FROM roles WHERE role_name = 'system_administrator'), 
    true, '$2b$12$fDNOG4IGDJqom7cdDsCJzu8WZ9AmSdkHB5gKu6tgy3clZeRNco1fi'
),
(
    'hr@recruitflow.se', 'HR', 'Manager', 
    (SELECT role_id FROM roles WHERE role_name = 'superuser'), 
    true, '$2b$12$p1.7ioFL6bRgnB0xJ6bAhu6FgLnoLsaAPKUEh9xb94reVm.HxSazG'
),
(
    'recruiter@recruitflow.se', 'John', 'Recruiter', 
    (SELECT role_id FROM roles WHERE role_name = 'recruiter'), 
    true, '$2b$12$YFjbKsCwd6cUs2dO8EwnY.Fw9sHCJcRTsqFkTE6At.i/8rCPaew4q'
),
(
    'candidate@gmail.com', 'Jane', 'Applicant', 
    (SELECT role_id FROM roles WHERE role_name = 'candidate'), 
    true, '$2b$12$XeEMwqaxrQq4z1vxwB2TWeiR3EUSqFxYwsHrhrgk2Jx3/3HW0EFve'
);

-- 4. Verify the data
SELECT 
    email, 
    first_name, 
    last_name, 
    is_active, 
    LEFT(password_hash, 30) || '...' as password_hash_preview
FROM users
ORDER BY email;

