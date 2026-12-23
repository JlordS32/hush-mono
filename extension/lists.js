// Written by build.py. Change the lists there.
const KEY_FORMATS = [["sk-proj-", 16], ["sk-svcacct-", 16], ["sk-admin-", 16], ["sk-ant-", 16], ["sk-or-", 16], ["sk_live_", 10], ["sk_test_", 10], ["rk_live_", 10], ["rk_test_", 10], ["whsec_", 16], ["ghp_", 16], ["gho_", 16], ["ghu_", 16], ["ghs_", 16], ["ghr_", 16], ["github_pat_", 16], ["glpat-", 16], ["gldt-", 16], ["AKIA", 16], ["ASIA", 16], ["AIza", 16], ["GOCSPX-", 16], ["xoxb-", 12], ["xoxp-", 12], ["xoxa-", 12], ["xoxe-", 12], ["xapp-", 12], ["hooks.slack.com/services/", 16], ["SG.", 20], ["npm_", 20], ["pypi-", 40], ["hf_", 20], ["dapi", 32], ["dop_v1_", 16], ["doo_v1_", 16], ["dor_v1_", 16], ["shpat_", 16], ["shpca_", 16], ["shppa_", 16], ["shpss_", 16], ["lin_api_", 16], ["ntn_", 16], ["pplx-", 16], ["glsa_", 16], ["glc_", 16], ["sntryu_", 16], ["sntrys_", 16], ["pscale_tkn_", 16], ["pscale_pw_", 16], ["eyJ", 24]];
const PLAIN_KEY_FORMATS = [["sk-", 20]];
const SECRET_NAMES = ["password", "passwd", "passphrase", "secret", "token", "api_key", "apikey", "access_key", "accesskey", "secret_key", "secretkey", "private_key", "privatekey"];
const CAPITALS_ONLY_NAMES = ["_KEY", "_PASS", "_PWD"];
const VALUE = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_+/=.!@#$%^&*:?~|";
const CODE_ENDS = ",;()[]{}";
