--
-- PostgreSQL database dump
--

\restrict 3ClUB28aNy5Uc0GSiZHLifJmXipPsPR6ZOAjrzfJnF2pxg5VUQMjSegdSAuTfDh

-- Dumped from database version 18.1
-- Dumped by pg_dump version 18.1

-- Started on 2026-02-12 17:44:26

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

--
-- TOC entry 2 (class 3079 OID 17148)
-- Name: pgcrypto; Type: EXTENSION; Schema: -; Owner: -
--

CREATE EXTENSION IF NOT EXISTS pgcrypto WITH SCHEMA public;


--
-- TOC entry 5072 (class 0 OID 0)
-- Dependencies: 2
-- Name: EXTENSION pgcrypto; Type: COMMENT; Schema: -; Owner: 
--

COMMENT ON EXTENSION pgcrypto IS 'cryptographic functions';


--
-- TOC entry 3 (class 3079 OID 25491)
-- Name: uuid-ossp; Type: EXTENSION; Schema: -; Owner: -
--

CREATE EXTENSION IF NOT EXISTS "uuid-ossp" WITH SCHEMA public;


--
-- TOC entry 5073 (class 0 OID 0)
-- Dependencies: 3
-- Name: EXTENSION "uuid-ossp"; Type: COMMENT; Schema: -; Owner: 
--

COMMENT ON EXTENSION "uuid-ossp" IS 'generate universally unique identifiers (UUIDs)';


--
-- TOC entry 918 (class 1247 OID 25390)
-- Name: job_status_enum; Type: TYPE; Schema: public; Owner: postgres
--

CREATE TYPE public.job_status_enum AS ENUM (
    'draft',
    'published',
    'archived',
    'closed'
);


ALTER TYPE public.job_status_enum OWNER TO postgres;

--
-- TOC entry 909 (class 1247 OID 17187)
-- Name: role_name_enum; Type: TYPE; Schema: public; Owner: postgres
--

CREATE TYPE public.role_name_enum AS ENUM (
    'candidate',
    'recruiter',
    'superuser',
    'system_administrator',
    'ADMIN',
    'USER',
    'MANAGER',
    'HR',
    'RECRUITER',
    'CANDIDATE'
);


ALTER TYPE public.role_name_enum OWNER TO postgres;

--
-- TOC entry 266 (class 1255 OID 17195)
-- Name: fn_update_timestamp(); Type: FUNCTION; Schema: public; Owner: postgres
--

CREATE FUNCTION public.fn_update_timestamp() RETURNS trigger
    LANGUAGE plpgsql
    AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$;


ALTER FUNCTION public.fn_update_timestamp() OWNER TO postgres;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- TOC entry 223 (class 1259 OID 25446)
-- Name: employment_types; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.employment_types (
    employment_type_id uuid DEFAULT gen_random_uuid() NOT NULL,
    display_name character varying(100) NOT NULL,
    internal_code character varying(50),
    is_deleted boolean DEFAULT false,
    created_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP,
    updated_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP
);


ALTER TABLE public.employment_types OWNER TO postgres;

--
-- TOC entry 224 (class 1259 OID 25459)
-- Name: job_postings; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.job_postings (
    job_id uuid DEFAULT gen_random_uuid() NOT NULL,
    reference_number character varying(50) NOT NULL,
    recruiter_id uuid NOT NULL,
    org_unit_id uuid,
    employment_type_id uuid,
    title character varying(255) NOT NULL,
    ad_text text NOT NULL,
    requirement_profile text NOT NULL,
    contact_details_json jsonb DEFAULT '[]'::jsonb,
    is_open_candidate_bank boolean DEFAULT false,
    status public.job_status_enum DEFAULT 'draft'::public.job_status_enum,
    publish_at timestamp with time zone,
    expires_at timestamp with time zone,
    is_deleted boolean DEFAULT false,
    created_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP,
    updated_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP
);


ALTER TABLE public.job_postings OWNER TO postgres;

--
-- TOC entry 225 (class 1259 OID 25503)
-- Name: modules; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.modules (
    module_id uuid DEFAULT gen_random_uuid() NOT NULL,
    module_key character varying(50) NOT NULL,
    display_name character varying(100) NOT NULL,
    icon_name character varying(50),
    sort_order integer DEFAULT 0,
    is_active boolean DEFAULT true,
    created_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP,
    updated_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP
);


ALTER TABLE public.modules OWNER TO postgres;

--
-- TOC entry 226 (class 1259 OID 25518)
-- Name: permission_keys; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.permission_keys (
    permission_key_id uuid DEFAULT gen_random_uuid() NOT NULL,
    key_name character varying(100) NOT NULL,
    description text,
    created_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP
);


ALTER TABLE public.permission_keys OWNER TO postgres;

--
-- TOC entry 227 (class 1259 OID 25531)
-- Name: permissions; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.permissions (
    permission_id uuid DEFAULT gen_random_uuid() NOT NULL,
    module_id uuid,
    permission_key_id uuid NOT NULL,
    display_name character varying(255) NOT NULL,
    is_active boolean DEFAULT true,
    created_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP,
    updated_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP
);


ALTER TABLE public.permissions OWNER TO postgres;

--
-- TOC entry 228 (class 1259 OID 25553)
-- Name: role_permissions; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.role_permissions (
    role_id uuid NOT NULL,
    permission_id uuid NOT NULL
);


ALTER TABLE public.role_permissions OWNER TO postgres;

--
-- TOC entry 221 (class 1259 OID 17196)
-- Name: roles; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.roles (
    role_id uuid DEFAULT gen_random_uuid() NOT NULL,
    role_name public.role_name_enum NOT NULL,
    description text,
    is_deleted boolean DEFAULT false,
    created_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP,
    updated_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP
);


ALTER TABLE public.roles OWNER TO postgres;

--
-- TOC entry 222 (class 1259 OID 17211)
-- Name: users; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public.users (
    user_id uuid DEFAULT gen_random_uuid() NOT NULL,
    external_id character varying(255),
    email character varying(255) NOT NULL,
    password_hash text,
    first_name character varying(100),
    last_name character varying(100),
    role_id uuid NOT NULL,
    org_unit_id uuid,
    is_external_consultant boolean DEFAULT false,
    mfa_enabled boolean DEFAULT false,
    last_login_at timestamp with time zone,
    is_active boolean DEFAULT true,
    is_deleted boolean DEFAULT false,
    deleted_at timestamp with time zone,
    created_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP,
    updated_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP
);


ALTER TABLE public.users OWNER TO postgres;

--
-- TOC entry 5061 (class 0 OID 25446)
-- Dependencies: 223
-- Data for Name: employment_types; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.employment_types (employment_type_id, display_name, internal_code, is_deleted, created_at, updated_at) FROM stdin;
e686b090-46e8-4073-b32e-31141f62f984	Permanent Employment	PERMANENT	f	2026-02-11 16:54:03.778417+05	2026-02-11 16:54:03.778417+05
5a95828b-44d4-4ad3-a303-6dda54d8fad1	Fixed-term Employment	FIXED_TERM	f	2026-02-11 16:54:03.778417+05	2026-02-11 16:54:03.778417+05
06036d03-28e3-44b8-90d8-666b74dd08e7	Substitute Employment	SUBSTITUTE	f	2026-02-11 16:54:03.778417+05	2026-02-11 16:54:03.778417+05
af830cd1-f45d-4cb4-8c79-f4207126ba33	Hourly Employment	HOURLY	f	2026-02-11 16:54:03.778417+05	2026-02-11 16:54:03.778417+05
\.


--
-- TOC entry 5062 (class 0 OID 25459)
-- Dependencies: 224
-- Data for Name: job_postings; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.job_postings (job_id, reference_number, recruiter_id, org_unit_id, employment_type_id, title, ad_text, requirement_profile, contact_details_json, is_open_candidate_bank, status, publish_at, expires_at, is_deleted, created_at, updated_at) FROM stdin;
\.


--
-- TOC entry 5063 (class 0 OID 25503)
-- Dependencies: 225
-- Data for Name: modules; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.modules (module_id, module_key, display_name, icon_name, sort_order, is_active, created_at, updated_at) FROM stdin;
62419a77-9db4-415e-95ce-9ab6f7e93bc7	recruitment	Recruitment Management	work	1	t	2026-02-12 10:41:16.866354+05	2026-02-12 10:41:16.866354+05
61bce0ec-0fc6-4065-843b-f0319aa71114	dashboard	Dashboard	dashboard	1	t	2026-02-12 15:53:40.7578+05	2026-02-12 15:53:40.7578+05
9e63a2d8-d8c5-4c70-a608-8f0ebf923b1d	candidates	Candidates	people	2	t	2026-02-12 15:53:40.7578+05	2026-02-12 15:53:40.7578+05
a6c1a720-2931-4c27-ad56-d3b2f2faaa56	jobs	Job Postings	work	3	t	2026-02-12 15:53:40.7578+05	2026-02-12 15:53:40.7578+05
3ef11b5a-4327-470e-a058-8dc37537f0c0	applications	Applications	assignment	4	t	2026-02-12 15:53:40.7578+05	2026-02-12 15:53:40.7578+05
8567b677-0c27-4d9d-a7c1-0c81d30aa8fe	reports	Reports	bar_chart	5	t	2026-02-12 15:53:40.7578+05	2026-02-12 15:53:40.7578+05
a63bf07a-4499-469d-aea5-b83f8ebad1cc	settings	Settings	settings	6	t	2026-02-12 15:53:40.7578+05	2026-02-12 15:53:40.7578+05
\.


--
-- TOC entry 5064 (class 0 OID 25518)
-- Dependencies: 226
-- Data for Name: permission_keys; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.permission_keys (permission_key_id, key_name, description, created_at) FROM stdin;
1bc69976-ff4d-4c8e-ad13-5d3397d063e3	CAN_CREATE_JOB	Allows the user to create new job advertisements	2026-02-12 10:41:16.866354+05
91e60b87-c593-48c8-9696-ef3b1f571263	read	Read permission	2026-02-12 15:53:40.7578+05
5a1a0ba0-e373-4afb-9182-6e8f081d4e67	create	Create permission	2026-02-12 15:53:40.7578+05
5687eb47-b6cb-460f-962e-2bb410eecd96	update	Update permission	2026-02-12 15:53:40.7578+05
de78a30c-ca25-4c19-b341-d9623879084e	delete	Delete permission	2026-02-12 15:53:40.7578+05
9b05a29e-d885-45fe-b806-d8bb3e8c65b1	manage	Manage permission	2026-02-12 15:53:40.7578+05
497f97d2-a7a1-4b43-b13f-89caaadbaef9	export	Export permission	2026-02-12 15:53:40.7578+05
642d2206-d990-4c1d-b061-41c8286c59c9	import	Import permission	2026-02-12 15:53:40.7578+05
20adb63b-77b9-4430-ba54-b4a7879b870f	approve	Approve permission	2026-02-12 15:53:40.7578+05
\.


--
-- TOC entry 5065 (class 0 OID 25531)
-- Dependencies: 227
-- Data for Name: permissions; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.permissions (permission_id, module_id, permission_key_id, display_name, is_active, created_at, updated_at) FROM stdin;
9db0c677-0ee9-40ec-9383-e5222e4607ae	62419a77-9db4-415e-95ce-9ab6f7e93bc7	1bc69976-ff4d-4c8e-ad13-5d3397d063e3	Create New Job Ad	t	2026-02-12 10:41:16.866354+05	2026-02-12 10:41:16.866354+05
3031134a-abc7-404d-a474-baa5266f2608	61bce0ec-0fc6-4065-843b-f0319aa71114	91e60b87-c593-48c8-9696-ef3b1f571263	dashboard.read	t	2026-02-12 15:53:40.7578+05	2026-02-12 15:53:40.7578+05
796d7b67-14f3-49fa-9354-ef6da07f87bf	9e63a2d8-d8c5-4c70-a608-8f0ebf923b1d	91e60b87-c593-48c8-9696-ef3b1f571263	candidates.read	t	2026-02-12 15:53:40.7578+05	2026-02-12 15:53:40.7578+05
d90e85d6-510a-49fb-995a-478a1ee3869d	9e63a2d8-d8c5-4c70-a608-8f0ebf923b1d	5a1a0ba0-e373-4afb-9182-6e8f081d4e67	candidates.create	t	2026-02-12 15:53:40.7578+05	2026-02-12 15:53:40.7578+05
ea2c5f53-fd8b-4f19-bda4-fa7b3a3b02c2	9e63a2d8-d8c5-4c70-a608-8f0ebf923b1d	5687eb47-b6cb-460f-962e-2bb410eecd96	candidates.update	t	2026-02-12 15:53:40.7578+05	2026-02-12 15:53:40.7578+05
c4c149b7-14f9-46a9-89d2-21a41d14f34f	9e63a2d8-d8c5-4c70-a608-8f0ebf923b1d	de78a30c-ca25-4c19-b341-d9623879084e	candidates.delete	t	2026-02-12 15:53:40.7578+05	2026-02-12 15:53:40.7578+05
d0d28302-557e-4055-9401-807b1e0a69cf	9e63a2d8-d8c5-4c70-a608-8f0ebf923b1d	497f97d2-a7a1-4b43-b13f-89caaadbaef9	candidates.export	t	2026-02-12 15:53:40.7578+05	2026-02-12 15:53:40.7578+05
2879712a-388e-4608-a6f2-b22ee6edf19a	a6c1a720-2931-4c27-ad56-d3b2f2faaa56	91e60b87-c593-48c8-9696-ef3b1f571263	jobs.read	t	2026-02-12 15:53:40.7578+05	2026-02-12 15:53:40.7578+05
e7bd0074-b33e-4a35-b8ec-b929fb679a43	a6c1a720-2931-4c27-ad56-d3b2f2faaa56	5a1a0ba0-e373-4afb-9182-6e8f081d4e67	jobs.create	t	2026-02-12 15:53:40.7578+05	2026-02-12 15:53:40.7578+05
29594c3b-e22f-4c62-b389-4a706f65eae0	a6c1a720-2931-4c27-ad56-d3b2f2faaa56	5687eb47-b6cb-460f-962e-2bb410eecd96	jobs.update	t	2026-02-12 15:53:40.7578+05	2026-02-12 15:53:40.7578+05
9a03c603-2308-494a-83d7-aa6024224aec	a6c1a720-2931-4c27-ad56-d3b2f2faaa56	de78a30c-ca25-4c19-b341-d9623879084e	jobs.delete	t	2026-02-12 15:53:40.7578+05	2026-02-12 15:53:40.7578+05
6bc23fb2-30df-4ec8-9c9d-869f0c5ac85f	a6c1a720-2931-4c27-ad56-d3b2f2faaa56	9b05a29e-d885-45fe-b806-d8bb3e8c65b1	jobs.manage	t	2026-02-12 15:53:40.7578+05	2026-02-12 15:53:40.7578+05
fe0fa5d6-8513-4848-b7cf-90dd472cb75d	3ef11b5a-4327-470e-a058-8dc37537f0c0	91e60b87-c593-48c8-9696-ef3b1f571263	applications.read	t	2026-02-12 15:53:40.7578+05	2026-02-12 15:53:40.7578+05
13a110cb-022d-4e87-a93f-48c830c15e5b	3ef11b5a-4327-470e-a058-8dc37537f0c0	5687eb47-b6cb-460f-962e-2bb410eecd96	applications.update	t	2026-02-12 15:53:40.7578+05	2026-02-12 15:53:40.7578+05
0fc77a04-74dc-4441-b565-836651edce3c	3ef11b5a-4327-470e-a058-8dc37537f0c0	20adb63b-77b9-4430-ba54-b4a7879b870f	applications.approve	t	2026-02-12 15:53:40.7578+05	2026-02-12 15:53:40.7578+05
e69056c7-09cb-41c9-9302-95a5ba2eb6cc	3ef11b5a-4327-470e-a058-8dc37537f0c0	497f97d2-a7a1-4b43-b13f-89caaadbaef9	applications.export	t	2026-02-12 15:53:40.7578+05	2026-02-12 15:53:40.7578+05
880b11aa-afed-45e5-805e-cf29ab1ace24	8567b677-0c27-4d9d-a7c1-0c81d30aa8fe	91e60b87-c593-48c8-9696-ef3b1f571263	reports.read	t	2026-02-12 15:53:40.7578+05	2026-02-12 15:53:40.7578+05
f3621c4e-7c5e-4a86-ad22-c4e6975af8d7	8567b677-0c27-4d9d-a7c1-0c81d30aa8fe	497f97d2-a7a1-4b43-b13f-89caaadbaef9	reports.export	t	2026-02-12 15:53:40.7578+05	2026-02-12 15:53:40.7578+05
ebb39672-f564-4e5c-a5c0-84e5f1078316	a63bf07a-4499-469d-aea5-b83f8ebad1cc	91e60b87-c593-48c8-9696-ef3b1f571263	settings.read	t	2026-02-12 15:53:40.7578+05	2026-02-12 15:53:40.7578+05
48b11449-171b-4fd0-8a13-6ea386be4c67	a63bf07a-4499-469d-aea5-b83f8ebad1cc	5687eb47-b6cb-460f-962e-2bb410eecd96	settings.update	t	2026-02-12 15:53:40.7578+05	2026-02-12 15:53:40.7578+05
0b32901f-091b-456b-bff8-66183257453e	a63bf07a-4499-469d-aea5-b83f8ebad1cc	9b05a29e-d885-45fe-b806-d8bb3e8c65b1	settings.manage	t	2026-02-12 15:53:40.7578+05	2026-02-12 15:53:40.7578+05
\.


--
-- TOC entry 5066 (class 0 OID 25553)
-- Dependencies: 228
-- Data for Name: role_permissions; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.role_permissions (role_id, permission_id) FROM stdin;
b7088b53-26f7-4224-906b-91bf7fccf88c	9db0c677-0ee9-40ec-9383-e5222e4607ae
ff51c259-f803-4de9-90e7-6ea433eabb13	3031134a-abc7-404d-a474-baa5266f2608
ff51c259-f803-4de9-90e7-6ea433eabb13	796d7b67-14f3-49fa-9354-ef6da07f87bf
ff51c259-f803-4de9-90e7-6ea433eabb13	d90e85d6-510a-49fb-995a-478a1ee3869d
ff51c259-f803-4de9-90e7-6ea433eabb13	ea2c5f53-fd8b-4f19-bda4-fa7b3a3b02c2
ff51c259-f803-4de9-90e7-6ea433eabb13	c4c149b7-14f9-46a9-89d2-21a41d14f34f
ff51c259-f803-4de9-90e7-6ea433eabb13	d0d28302-557e-4055-9401-807b1e0a69cf
ff51c259-f803-4de9-90e7-6ea433eabb13	2879712a-388e-4608-a6f2-b22ee6edf19a
ff51c259-f803-4de9-90e7-6ea433eabb13	e7bd0074-b33e-4a35-b8ec-b929fb679a43
ff51c259-f803-4de9-90e7-6ea433eabb13	29594c3b-e22f-4c62-b389-4a706f65eae0
ff51c259-f803-4de9-90e7-6ea433eabb13	9a03c603-2308-494a-83d7-aa6024224aec
ff51c259-f803-4de9-90e7-6ea433eabb13	6bc23fb2-30df-4ec8-9c9d-869f0c5ac85f
ff51c259-f803-4de9-90e7-6ea433eabb13	fe0fa5d6-8513-4848-b7cf-90dd472cb75d
ff51c259-f803-4de9-90e7-6ea433eabb13	13a110cb-022d-4e87-a93f-48c830c15e5b
ff51c259-f803-4de9-90e7-6ea433eabb13	0fc77a04-74dc-4441-b565-836651edce3c
ff51c259-f803-4de9-90e7-6ea433eabb13	e69056c7-09cb-41c9-9302-95a5ba2eb6cc
ff51c259-f803-4de9-90e7-6ea433eabb13	880b11aa-afed-45e5-805e-cf29ab1ace24
ff51c259-f803-4de9-90e7-6ea433eabb13	f3621c4e-7c5e-4a86-ad22-c4e6975af8d7
ff51c259-f803-4de9-90e7-6ea433eabb13	ebb39672-f564-4e5c-a5c0-84e5f1078316
ff51c259-f803-4de9-90e7-6ea433eabb13	48b11449-171b-4fd0-8a13-6ea386be4c67
ff51c259-f803-4de9-90e7-6ea433eabb13	0b32901f-091b-456b-bff8-66183257453e
d2f78746-88e2-4636-8e17-3ee174b6bba6	3031134a-abc7-404d-a474-baa5266f2608
d2f78746-88e2-4636-8e17-3ee174b6bba6	796d7b67-14f3-49fa-9354-ef6da07f87bf
d2f78746-88e2-4636-8e17-3ee174b6bba6	d90e85d6-510a-49fb-995a-478a1ee3869d
d2f78746-88e2-4636-8e17-3ee174b6bba6	ea2c5f53-fd8b-4f19-bda4-fa7b3a3b02c2
d2f78746-88e2-4636-8e17-3ee174b6bba6	d0d28302-557e-4055-9401-807b1e0a69cf
d2f78746-88e2-4636-8e17-3ee174b6bba6	2879712a-388e-4608-a6f2-b22ee6edf19a
d2f78746-88e2-4636-8e17-3ee174b6bba6	e7bd0074-b33e-4a35-b8ec-b929fb679a43
d2f78746-88e2-4636-8e17-3ee174b6bba6	29594c3b-e22f-4c62-b389-4a706f65eae0
d2f78746-88e2-4636-8e17-3ee174b6bba6	fe0fa5d6-8513-4848-b7cf-90dd472cb75d
d2f78746-88e2-4636-8e17-3ee174b6bba6	13a110cb-022d-4e87-a93f-48c830c15e5b
d2f78746-88e2-4636-8e17-3ee174b6bba6	0fc77a04-74dc-4441-b565-836651edce3c
d2f78746-88e2-4636-8e17-3ee174b6bba6	880b11aa-afed-45e5-805e-cf29ab1ace24
148468be-1fdd-4917-8815-fbfb1320c94a	3031134a-abc7-404d-a474-baa5266f2608
148468be-1fdd-4917-8815-fbfb1320c94a	2879712a-388e-4608-a6f2-b22ee6edf19a
148468be-1fdd-4917-8815-fbfb1320c94a	fe0fa5d6-8513-4848-b7cf-90dd472cb75d
\.


--
-- TOC entry 5059 (class 0 OID 17196)
-- Dependencies: 221
-- Data for Name: roles; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.roles (role_id, role_name, description, is_deleted, created_at, updated_at) FROM stdin;
3cdc9640-93e2-4c4c-a91e-eaa6a59b82a6	candidate	External applicant managing their own profile and applications.	f	2026-02-09 10:09:13.844883+05	2026-02-09 10:09:13.844883+05
f43a3aae-f6c2-4645-87eb-5857a29ce525	recruiter	Internal user managing recruitment projects and advertisements.	f	2026-02-09 10:09:13.844883+05	2026-02-09 10:09:13.844883+05
b7088b53-26f7-4224-906b-91bf7fccf88c	superuser	High-level oversight of recruitment within their organizational unit.	f	2026-02-09 10:09:13.844883+05	2026-02-09 10:09:13.844883+05
71297c25-c5fe-4531-91db-9fa4926f8ad8	system_administrator	Manages system-wide settings and role-based permissions.	f	2026-02-09 10:09:13.844883+05	2026-02-09 10:09:13.844883+05
ff51c259-f803-4de9-90e7-6ea433eabb13	ADMIN	System Administrator with full access	f	2026-02-12 15:53:40.7578+05	2026-02-12 15:53:40.7578+05
a02c8545-a9fc-41a1-a8be-f04db428e44f	HR	HR Manager with hiring permissions	f	2026-02-12 15:53:40.7578+05	2026-02-12 15:53:40.7578+05
d2f78746-88e2-4636-8e17-3ee174b6bba6	RECRUITER	Recruiter with candidate and job management	f	2026-02-12 15:53:40.7578+05	2026-02-12 15:53:40.7578+05
a2e186f1-50fd-4cd8-ae38-cff5badfe0dd	MANAGER	Department Manager with team oversight	f	2026-02-12 15:53:40.7578+05	2026-02-12 15:53:40.7578+05
075c3400-cd4a-4536-8430-58cf7341c80f	USER	General User with limited access	f	2026-02-12 15:53:40.7578+05	2026-02-12 15:53:40.7578+05
148468be-1fdd-4917-8815-fbfb1320c94a	CANDIDATE	Job Candidate with application access	f	2026-02-12 15:53:40.7578+05	2026-02-12 15:53:40.7578+05
\.


--
-- TOC entry 5060 (class 0 OID 17211)
-- Dependencies: 222
-- Data for Name: users; Type: TABLE DATA; Schema: public; Owner: postgres
--

COPY public.users (user_id, external_id, email, password_hash, first_name, last_name, role_id, org_unit_id, is_external_consultant, mfa_enabled, last_login_at, is_active, is_deleted, deleted_at, created_at, updated_at) FROM stdin;
756a9119-869b-460b-a92e-18314bbaa01c	\N	admin@recruitflow.com	$2b$12$VrZT/PT24.UhikHK.lxNieLRvYseO5SgVvYMEt5kdo9Eu4J/eZxRe	System	Administrator	b7088b53-26f7-4224-906b-91bf7fccf88c	\N	f	f	\N	t	f	\N	2026-02-11 16:59:42.33168+05	2026-02-12 14:11:21.637103+05
b017c27e-3353-4499-85fc-8d8b1c18ddb5	\N	admin@recruitment.test	$2b$12$yZlblvzEstvgZbP9YFj6eOD5pQskvhPChUpRMT1HtrFT6mlebZ48q	Admin	User	ff51c259-f803-4de9-90e7-6ea433eabb13	\N	f	f	\N	t	f	\N	2026-02-12 15:53:40.7578+05	2026-02-12 15:53:40.7578+05
f5c57898-a55b-42f8-a0c3-d82ac9873169	\N	recruiter@recruitment.test	$2b$12$VTxtCcXnO1kxU8HplZwAO.RhT8TYWP9fDSIrrkaxtA7Ru5FtSOSd.	Jane	Recruiter	d2f78746-88e2-4636-8e17-3ee174b6bba6	\N	f	f	\N	t	f	\N	2026-02-12 15:53:40.7578+05	2026-02-12 15:53:40.7578+05
b8b57614-8055-446c-8c84-5e05149135fa	\N	candidate@recruitment.test	$2b$12$twdAhzlOH9xApEXMwhUCFuLXOuuZu/Xvrm.DdXnIdxGlNsBeDwpL.	John	Candidate	148468be-1fdd-4917-8815-fbfb1320c94a	\N	f	f	\N	t	f	\N	2026-02-12 15:53:40.7578+05	2026-02-12 15:53:40.7578+05
e0fa8427-0e75-45b7-9889-76eed7bc352f	110397065015881722550	shahidsm555@gmail.com	\N	Shahid	Manzoor	148468be-1fdd-4917-8815-fbfb1320c94a	\N	f	f	2026-02-12 16:01:33.152106+05	t	f	\N	2026-02-12 16:01:33.00989+05	2026-02-12 16:01:33.143915+05
0f457c51-9e6e-4e54-b1b1-1f140476806e	\N	admin@recruitflow.se	$2b$12$hDLuN.Rc9RVY3mbWYV5et.P/BabbhaF8M.UC0uFHu4no/QPJ7cBEG	System	Administrator	ff51c259-f803-4de9-90e7-6ea433eabb13	\N	f	f	2026-02-12 17:20:23.363443+05	t	f	\N	2026-02-09 10:12:03.458523+05	2026-02-12 17:20:22.962442+05
\.


--
-- TOC entry 4882 (class 2606 OID 25458)
-- Name: employment_types employment_types_display_name_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.employment_types
    ADD CONSTRAINT employment_types_display_name_key UNIQUE (display_name);


--
-- TOC entry 4884 (class 2606 OID 25456)
-- Name: employment_types employment_types_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.employment_types
    ADD CONSTRAINT employment_types_pkey PRIMARY KEY (employment_type_id);


--
-- TOC entry 4886 (class 2606 OID 25478)
-- Name: job_postings job_postings_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.job_postings
    ADD CONSTRAINT job_postings_pkey PRIMARY KEY (job_id);


--
-- TOC entry 4888 (class 2606 OID 25480)
-- Name: job_postings job_postings_reference_number_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.job_postings
    ADD CONSTRAINT job_postings_reference_number_key UNIQUE (reference_number);


--
-- TOC entry 4890 (class 2606 OID 25517)
-- Name: modules modules_module_key_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.modules
    ADD CONSTRAINT modules_module_key_key UNIQUE (module_key);


--
-- TOC entry 4892 (class 2606 OID 25515)
-- Name: modules modules_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.modules
    ADD CONSTRAINT modules_pkey PRIMARY KEY (module_id);


--
-- TOC entry 4894 (class 2606 OID 25530)
-- Name: permission_keys permission_keys_key_name_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.permission_keys
    ADD CONSTRAINT permission_keys_key_name_key UNIQUE (key_name);


--
-- TOC entry 4896 (class 2606 OID 25528)
-- Name: permission_keys permission_keys_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.permission_keys
    ADD CONSTRAINT permission_keys_pkey PRIMARY KEY (permission_key_id);


--
-- TOC entry 4898 (class 2606 OID 25542)
-- Name: permissions permissions_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.permissions
    ADD CONSTRAINT permissions_pkey PRIMARY KEY (permission_id);


--
-- TOC entry 4900 (class 2606 OID 25559)
-- Name: role_permissions role_permissions_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.role_permissions
    ADD CONSTRAINT role_permissions_pkey PRIMARY KEY (role_id, permission_id);


--
-- TOC entry 4872 (class 2606 OID 17208)
-- Name: roles roles_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.roles
    ADD CONSTRAINT roles_pkey PRIMARY KEY (role_id);


--
-- TOC entry 4874 (class 2606 OID 17210)
-- Name: roles roles_role_name_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.roles
    ADD CONSTRAINT roles_role_name_key UNIQUE (role_name);


--
-- TOC entry 4876 (class 2606 OID 17231)
-- Name: users users_email_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_email_key UNIQUE (email);


--
-- TOC entry 4878 (class 2606 OID 17229)
-- Name: users users_external_id_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_external_id_key UNIQUE (external_id);


--
-- TOC entry 4880 (class 2606 OID 17227)
-- Name: users users_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_pkey PRIMARY KEY (user_id);


--
-- TOC entry 4910 (class 2620 OID 25570)
-- Name: modules tr_modules_updated_at; Type: TRIGGER; Schema: public; Owner: postgres
--

CREATE TRIGGER tr_modules_updated_at BEFORE UPDATE ON public.modules FOR EACH ROW EXECUTE FUNCTION public.fn_update_timestamp();


--
-- TOC entry 4911 (class 2620 OID 25571)
-- Name: permissions tr_permissions_updated_at; Type: TRIGGER; Schema: public; Owner: postgres
--

CREATE TRIGGER tr_permissions_updated_at BEFORE UPDATE ON public.permissions FOR EACH ROW EXECUTE FUNCTION public.fn_update_timestamp();


--
-- TOC entry 4908 (class 2620 OID 17237)
-- Name: roles tr_roles_updated_at; Type: TRIGGER; Schema: public; Owner: postgres
--

CREATE TRIGGER tr_roles_updated_at BEFORE UPDATE ON public.roles FOR EACH ROW EXECUTE FUNCTION public.fn_update_timestamp();


--
-- TOC entry 4909 (class 2620 OID 17238)
-- Name: users tr_users_updated_at; Type: TRIGGER; Schema: public; Owner: postgres
--

CREATE TRIGGER tr_users_updated_at BEFORE UPDATE ON public.users FOR EACH ROW EXECUTE FUNCTION public.fn_update_timestamp();


--
-- TOC entry 4902 (class 2606 OID 25486)
-- Name: job_postings job_postings_employment_type_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.job_postings
    ADD CONSTRAINT job_postings_employment_type_id_fkey FOREIGN KEY (employment_type_id) REFERENCES public.employment_types(employment_type_id);


--
-- TOC entry 4903 (class 2606 OID 25481)
-- Name: job_postings job_postings_recruiter_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.job_postings
    ADD CONSTRAINT job_postings_recruiter_id_fkey FOREIGN KEY (recruiter_id) REFERENCES public.users(user_id);


--
-- TOC entry 4904 (class 2606 OID 25543)
-- Name: permissions permissions_module_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.permissions
    ADD CONSTRAINT permissions_module_id_fkey FOREIGN KEY (module_id) REFERENCES public.modules(module_id) ON DELETE CASCADE;


--
-- TOC entry 4905 (class 2606 OID 25548)
-- Name: permissions permissions_permission_key_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.permissions
    ADD CONSTRAINT permissions_permission_key_id_fkey FOREIGN KEY (permission_key_id) REFERENCES public.permission_keys(permission_key_id);


--
-- TOC entry 4906 (class 2606 OID 25565)
-- Name: role_permissions role_permissions_permission_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.role_permissions
    ADD CONSTRAINT role_permissions_permission_id_fkey FOREIGN KEY (permission_id) REFERENCES public.permissions(permission_id) ON DELETE CASCADE;


--
-- TOC entry 4907 (class 2606 OID 25560)
-- Name: role_permissions role_permissions_role_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.role_permissions
    ADD CONSTRAINT role_permissions_role_id_fkey FOREIGN KEY (role_id) REFERENCES public.roles(role_id) ON DELETE CASCADE;


--
-- TOC entry 4901 (class 2606 OID 17232)
-- Name: users users_role_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public.users
    ADD CONSTRAINT users_role_id_fkey FOREIGN KEY (role_id) REFERENCES public.roles(role_id);


-- Completed on 2026-02-12 17:44:27

--
-- PostgreSQL database dump complete
--

\unrestrict 3ClUB28aNy5Uc0GSiZHLifJmXipPsPR6ZOAjrzfJnF2pxg5VUQMjSegdSAuTfDh

