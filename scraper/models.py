"""
Data models and school registry for SchoolCamp scraper.

985 universities  : 39 total
211 universities  : 116 total (all 985 are also 211)

Note: University web portals change their URL structure frequently.
      If a URL returns 404, check the school's official graduate-school
      homepage and update search_urls accordingly.
"""
from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Optional


@dataclass
class CampNotice:
    """Single camp / guaranteed admission notice entry."""
    school_name: str
    school_code: str
    department: str
    title: str
    notice_type: str          # summer / winter / exempt / other
    publish_date: Optional[str] = None
    deadline: Optional[str] = None
    url: str = ""
    summary: str = ""
    crawl_time: str = field(
        default_factory=lambda: datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )
    is_985: bool = False
    is_211: bool = False

    def to_dict(self):
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict):
        return cls(**{k: v for k, v in data.items() if k in cls.__dataclass_fields__})

    @property
    def type_label(self) -> str:
        mapping = {
            "summer": "Summer Camp",
            "winter": "Winter Camp",
            "exempt": "Guaranteed Postgraduate Admission",
            "baoyan": "Guaranteed Postgraduate Admission",  # backward compatibility
            "other":  "Other",
        }
        return mapping.get(self.notice_type, self.notice_type)

    @property
    def school_tags(self) -> str:
        tags = []
        if self.is_985:
            tags.append("985")
        if self.is_211:
            tags.append("211")
        return "/".join(tags) if tags else ""


# ---------------------------------------------------------------------------
# School registry  (key = short code used on the command line)
# Fields:
#   name        : English display name
#   is_985      : True if national 985 Project university
#   is_211      : True if national 211 Project university (always True here)
#   base_url    : graduate-school root (used to resolve relative links)
#   ssl_verify  : False for sites with cert issues (self-signed / hostname mismatch)
#   search_urls : notice-list pages to scrape; empty list = scrape base_url homepage
# ---------------------------------------------------------------------------

# ============================================================
# Section 1 - 985 Universities (39 total)
# ============================================================
_985 = {
    "pku": {
        "name": "Peking University",
        "is_985": True, "is_211": True,
        "base_url": "https://grs.pku.edu.cn",
        "ssl_verify": True,
        "search_urls": ["https://grs.pku.edu.cn/tzgg/index.htm"],
    },
    "tsinghua": {
        "name": "Tsinghua University",
        "is_985": True, "is_211": True,
        "base_url": "https://yz.tsinghua.edu.cn",
        "ssl_verify": True,
        "search_urls": ["https://yz.tsinghua.edu.cn/"],
    },
    "fudan": {
        "name": "Fudan University",
        "is_985": True, "is_211": True,
        "base_url": "https://gs.fudan.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://gs.fudan.edu.cn/tzgg/list.htm"],
    },
    "sjtu": {
        "name": "Shanghai Jiao Tong University",
        "is_985": True, "is_211": True,
        "base_url": "https://yzb.sjtu.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yzb.sjtu.edu.cn/"],
    },
    "zju": {
        "name": "Zhejiang University",
        "is_985": True, "is_211": True,
        "base_url": "http://www.grs.zju.edu.cn",
        "ssl_verify": False,
        "search_urls": ["http://www.grs.zju.edu.cn/tzgg/list.htm"],
    },
    "nju": {
        "name": "Nanjing University",
        "is_985": True, "is_211": True,
        "base_url": "http://yzb.nju.edu.cn",
        "ssl_verify": False,
        "search_urls": ["http://yzb.nju.edu.cn/"],
    },
    "ustc": {
        "name": "University of Science and Technology of China",
        "is_985": True, "is_211": True,
        "base_url": "https://gradschool.ustc.edu.cn",
        "ssl_verify": True,
        "search_urls": ["https://gradschool.ustc.edu.cn/"],
    },
    "whu": {
        "name": "Wuhan University",
        "is_985": True, "is_211": True,
        "base_url": "https://gs.whu.edu.cn",
        "ssl_verify": True,
        "search_urls": [
            "https://gs.whu.edu.cn/tzgg/qb.htm",
            "https://gs.whu.edu.cn/tzgg.htm",
        ],
    },
    "hust": {
        "name": "Huazhong University of Science and Technology",
        "is_985": True, "is_211": True,
        "base_url": "https://gs.hust.edu.cn",
        "ssl_verify": True,
        "search_urls": [
            "https://gs.hust.edu.cn/tzgg/kcjksap.htm",
            "https://gs.hust.edu.cn/",
        ],
    },
    "scu": {
        "name": "Sichuan University",
        "is_985": True, "is_211": True,
        "base_url": "https://yz.scu.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yz.scu.edu.cn/"],
    },
    "sysu": {
        "name": "Sun Yat-sen University",
        "is_985": True, "is_211": True,
        "base_url": "https://graduate.sysu.edu.cn",
        "ssl_verify": True,
        "search_urls": [
            "https://graduate.sysu.edu.cn/news",
            "https://graduate.sysu.edu.cn/notice",
        ],
    },
    "scut": {
        "name": "South China University of Technology",
        "is_985": True, "is_211": True,
        "base_url": "https://www2.scut.edu.cn",
        "ssl_verify": True,
        "search_urls": ["https://www2.scut.edu.cn/graduate/2290/list.htm"],
    },
    "hit": {
        "name": "Harbin Institute of Technology",
        "is_985": True, "is_211": True,
        "base_url": "https://gs.hit.edu.cn",
        "ssl_verify": True,
        "search_urls": ["https://gs.hit.edu.cn/"],
    },
    "xjtu": {
        "name": "Xi'an Jiaotong University",
        "is_985": True, "is_211": True,
        "base_url": "https://gs.xjtu.edu.cn",
        "ssl_verify": True,
        "search_urls": [
            "https://gs.xjtu.edu.cn/tzgg.htm",
            "https://gs.xjtu.edu.cn/tzgg/pygz.htm",
            "https://gs.xjtu.edu.cn/tzgg/zsgz.htm",
        ],
    },
    "tju": {
        "name": "Tianjin University",
        "is_985": True, "is_211": True,
        "base_url": "https://gs.tju.edu.cn",
        "ssl_verify": True,
        "search_urls": [
            "https://gs.tju.edu.cn/pygz/pytz.htm",
            "https://gs.tju.edu.cn/",
        ],
    },
    "seu": {
        "name": "Southeast University",
        "is_985": True, "is_211": True,
        "base_url": "https://yzb.seu.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yzb.seu.edu.cn/"],
    },
    "dlut": {
        "name": "Dalian University of Technology",
        "is_985": True, "is_211": True,
        "base_url": "https://gs.dlut.edu.cn",
        "ssl_verify": True,
        "search_urls": ["https://gs.dlut.edu.cn/"],
    },
    "cqu": {
        "name": "Chongqing University",
        "is_985": True, "is_211": True,
        "base_url": "http://graduate.cqu.edu.cn",
        "ssl_verify": False,
        "search_urls": ["http://graduate.cqu.edu.cn/"],
    },
    "buaa": {
        "name": "Beihang University",
        "is_985": True, "is_211": True,
        "base_url": "https://graduate.buaa.edu.cn",
        "ssl_verify": True,
        "search_urls": ["https://graduate.buaa.edu.cn/"],
    },
    "bit": {
        "name": "Beijing Institute of Technology",
        "is_985": True, "is_211": True,
        "base_url": "https://grd.bit.edu.cn",
        "ssl_verify": True,
        "search_urls": ["https://grd.bit.edu.cn/"],
    },
    "tongji": {
        "name": "Tongji University",
        "is_985": True, "is_211": True,
        "base_url": "https://yz.tongji.edu.cn",
        "ssl_verify": True,
        "search_urls": ["https://yz.tongji.edu.cn/"],
    },
    "ruc": {
        "name": "Renmin University of China",
        "is_985": True, "is_211": True,
        "base_url": "https://pgs.ruc.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://pgs.ruc.edu.cn/"],
    },
    "nankai": {
        "name": "Nankai University",
        "is_985": True, "is_211": True,
        "base_url": "https://graduate.nankai.edu.cn",
        "ssl_verify": True,
        "search_urls": ["https://graduate.nankai.edu.cn/"],
    },
    "jlu": {
        "name": "Jilin University",
        "is_985": True, "is_211": True,
        "base_url": "https://yjsy.jlu.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yjsy.jlu.edu.cn/"],
    },
    "sdu": {
        "name": "Shandong University",
        "is_985": True, "is_211": True,
        "base_url": "https://yz.sdu.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yz.sdu.edu.cn/"],
    },
    "xmu": {
        "name": "Xiamen University",
        "is_985": True, "is_211": True,
        "base_url": "https://gs.xmu.edu.cn",
        "ssl_verify": True,
        "search_urls": ["https://gs.xmu.edu.cn/"],
    },
    "hnu": {
        "name": "Hunan University",
        "is_985": True, "is_211": True,
        "base_url": "http://gra.hnu.edu.cn",
        "ssl_verify": False,
        "search_urls": ["http://gra.hnu.edu.cn/"],
    },
    "csu": {
        "name": "Central South University",
        "is_985": True, "is_211": True,
        "base_url": "https://gra.csu.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://gra.csu.edu.cn/"],
    },
    "lzu": {
        "name": "Lanzhou University",
        "is_985": True, "is_211": True,
        "base_url": "http://yz.lzu.edu.cn",
        "ssl_verify": False,
        "search_urls": ["http://yz.lzu.edu.cn/"],
        "headers": {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            "Referer": "http://yz.lzu.edu.cn/",
        },
    },
    "nwpu": {
        "name": "Northwestern Polytechnical University",
        "is_985": True, "is_211": True,
        "base_url": "https://gs.nwpu.edu.cn",
        "ssl_verify": True,
        "search_urls": ["https://gs.nwpu.edu.cn/"],
    },
    "neu": {
        "name": "Northeastern University",
        "is_985": True, "is_211": True,
        "base_url": "http://yz.neu.edu.cn",
        "ssl_verify": False,
        "search_urls": ["http://yz.neu.edu.cn/"],
    },
    "nudt": {
        "name": "National University of Defense Technology",
        "is_985": True, "is_211": True,
        "base_url": "https://www.nudt.edu.cn",
        "ssl_verify": True,
        "search_urls": ["https://www.nudt.edu.cn/"],
    },
    "nwu_agri": {
        "name": "Northwest A&F University",
        "is_985": True, "is_211": True,
        "base_url": "https://gs.nwsuaf.edu.cn",
        "ssl_verify": True,
        "search_urls": ["https://gs.nwsuaf.edu.cn/"],
    },
    "cau": {
        "name": "China Agricultural University",
        "is_985": True, "is_211": True,
        "base_url": "https://yz.cau.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yz.cau.edu.cn/"],
    },
    "bnu": {
        "name": "Beijing Normal University",
        "is_985": True, "is_211": True,
        "base_url": "https://yz.bnu.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yz.bnu.edu.cn/"],
    },
    "ecnu": {
        "name": "East China Normal University",
        "is_985": True, "is_211": True,
        "base_url": "https://yjsy.ecnu.edu.cn",
        "ssl_verify": True,
        "search_urls": ["https://yjsy.ecnu.edu.cn/"],
    },
    "uestc": {
        "name": "University of Electronic Science and Technology of China",
        "is_985": True, "is_211": True,
        "base_url": "https://gr.uestc.edu.cn",
        "ssl_verify": True,
        "search_urls": ["https://gr.uestc.edu.cn/"],
    },
    "ouc": {
        "name": "Ocean University of China",
        "is_985": True, "is_211": True,
        "base_url": "http://grad.ouc.edu.cn",
        "ssl_verify": False,
        "search_urls": ["http://grad.ouc.edu.cn/"],
    },
    "ynu": {
        "name": "Yunnan University",
        "is_985": True, "is_211": True,
        "base_url": "http://www.grs.ynu.edu.cn",
        "ssl_verify": False,
        "search_urls": ["http://www.grs.ynu.edu.cn/"],
    },
    "xju": {
        "name": "Xinjiang University",
        "is_985": True, "is_211": True,
        "base_url": "https://gs.xju.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://gs.xju.edu.cn/"],
    },
    "hainanu": {
        "name": "Hainan University",
        "is_985": True, "is_211": True,
        "base_url": "https://www.hainanu.edu.cn/yjsy",
        "ssl_verify": False,
        "search_urls": ["https://www.hainanu.edu.cn/yjsy/"],
    },
}  # 39 entries

# ============================================================
# Section 2 - 211-only Universities (not 985)
# ============================================================
_211_only = {

    # --- Beijing ---
    "bjtu": {
        "name": "Beijing Jiaotong University",
        "is_985": False, "is_211": True,
        "base_url": "https://gs.bjtu.edu.cn",
        "ssl_verify": True,
        "search_urls": ["https://gs.bjtu.edu.cn/"],
    },
    "bupt": {
        "name": "Beijing University of Posts and Telecommunications",
        "is_985": False, "is_211": True,
        "base_url": "https://yzb.bupt.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yzb.bupt.edu.cn/"],
        "headers": {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9",
            "Referer": "https://yzb.bupt.edu.cn/",
        },
    },
    "cumtb": {
        "name": "China University of Mining and Technology (Beijing)",
        "is_985": False, "is_211": True,
        "base_url": "http://yz.cumtb.edu.cn",
        "ssl_verify": False,
        "search_urls": ["http://yz.cumtb.edu.cn/"],
        "timeout": 45,
    },
    "cup": {
        "name": "China University of Petroleum (Beijing)",
        "is_985": False, "is_211": True,
        "base_url": "https://www.cup.edu.cn/yjs",
        "ssl_verify": False,
        "search_urls": ["https://www.cup.edu.cn/yjs/"],
    },
    "cugb": {
        "name": "China University of Geosciences (Beijing)",
        "is_985": False, "is_211": True,
        "base_url": "https://graduate.cugb.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://graduate.cugb.edu.cn/"],
    },
    "uibe": {
        "name": "University of International Business and Economics",
        "is_985": False, "is_211": True,
        "base_url": "https://yz.uibe.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yz.uibe.edu.cn/"],
    },
    "cufe": {
        "name": "Central University of Finance and Economics",
        "is_985": False, "is_211": True,
        "base_url": "https://gs.cufe.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://gs.cufe.edu.cn/"],
    },
    "bfsu": {
        "name": "Beijing Foreign Studies University",
        "is_985": False, "is_211": True,
        "base_url": "https://graduate.bfsu.edu.cn",
        "ssl_verify": True,
        "search_urls": ["https://graduate.bfsu.edu.cn/"],
    },
    "blcu": {
        "name": "Beijing Language and Culture University",
        "is_985": False, "is_211": True,
        "base_url": "https://yjsy.blcu.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yjsy.blcu.edu.cn/"],
    },
    "cafa": {
        "name": "Central Academy of Fine Arts",
        "is_985": False, "is_211": True,
        "base_url": "https://www.cafa.edu.cn",
        "ssl_verify": True,
        "search_urls": ["https://www.cafa.edu.cn/"],
    },
    "ccom": {
        "name": "Central Conservatory of Music",
        "is_985": False, "is_211": True,
        "base_url": "https://www.ccom.edu.cn",
        "ssl_verify": True,
        "search_urls": ["https://www.ccom.edu.cn/"],
    },
    "cuc": {
        "name": "Communication University of China",
        "is_985": False, "is_211": True,
        "base_url": "https://yz.cuc.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yz.cuc.edu.cn/"],
    },
    "ustb": {
        "name": "University of Science and Technology Beijing",
        "is_985": False, "is_211": True,
        "base_url": "https://gs.ustb.edu.cn",
        "ssl_verify": True,
        "search_urls": ["https://gs.ustb.edu.cn/"],
    },
    "ncepu": {
        "name": "North China Electric Power University",
        "is_985": False, "is_211": True,
        "base_url": "https://yjsy.ncepu.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yjsy.ncepu.edu.cn/"],
    },
    "cupl": {
        "name": "China University of Political Science and Law",
        "is_985": False, "is_211": True,
        "base_url": "http://yjsy.cupl.edu.cn",
        "ssl_verify": False,
        "search_urls": ["http://yjsy.cupl.edu.cn/"],
    },
    "cbcgdf_ruc": {
        "name": "Minzu University of China",
        "is_985": False, "is_211": True,
        "base_url": "https://yjsy.muc.edu.cn",
        "ssl_verify": True,
        "search_urls": ["https://yjsy.muc.edu.cn/"],
    },
    "casc": {
        "name": "Beijing Sport University",
        "is_985": False, "is_211": True,
        "base_url": "http://grs.bsu.edu.cn",
        "ssl_verify": False,
        "search_urls": ["http://grs.bsu.edu.cn/"],
    },

    # --- Tianjin ---
    "tjmu": {
        "name": "Tianjin Medical University",
        "is_985": False, "is_211": True,
        "base_url": "https://gs.tmu.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://gs.tmu.edu.cn/"],
    },

    # --- Hebei ---
    "hebut": {
        "name": "Hebei University of Technology",
        "is_985": False, "is_211": True,
        "base_url": "https://yjs.hebut.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yjs.hebut.edu.cn/"],
    },

    # --- Shanxi ---
    "tyut": {
        "name": "Taiyuan University of Technology",
        "is_985": False, "is_211": True,
        "base_url": "https://gs.tyut.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://gs.tyut.edu.cn/"],
    },

    # --- Inner Mongolia ---
    "imu": {
        "name": "Inner Mongolia University",
        "is_985": False, "is_211": True,
        "base_url": "https://gs.imu.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://gs.imu.edu.cn/"],
    },

    # --- Liaoning ---
    "dmu": {
        "name": "Dalian Maritime University",
        "is_985": False, "is_211": True,
        "base_url": "https://yjs.dlmu.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yjs.dlmu.edu.cn/"],
    },
    "cmu": {
        "name": "China Medical University",
        "is_985": False, "is_211": True,
        "base_url": "https://www.cmu.edu.cn/yjsy",
        "ssl_verify": False,
        "search_urls": ["https://www.cmu.edu.cn/yjsy/"],
    },
    "lnu": {
        "name": "Liaoning University",
        "is_985": False, "is_211": True,
        "base_url": "https://grs.lnu.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://grs.lnu.edu.cn/"],
    },

    # --- Jilin ---
    "ybu": {
        "name": "Yanbian University",
        "is_985": False, "is_211": True,
        "base_url": "https://grad.ybu.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://grad.ybu.edu.cn/"],
    },

    # --- Heilongjiang ---
    "heu": {
        "name": "Harbin Engineering University",
        "is_985": False, "is_211": True,
        "base_url": "https://yzb.hrbeu.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yzb.hrbeu.edu.cn/"],
    },
    "hlju": {
        "name": "Heilongjiang University",
        "is_985": False, "is_211": True,
        "base_url": "https://yjsy.hlju.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yjsy.hlju.edu.cn/"],
    },
    "neau": {
        "name": "Northeast Agricultural University",
        "is_985": False, "is_211": True,
        "base_url": "https://yjs.neau.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yjs.neau.edu.cn/"],
    },
    "nefu": {
        "name": "Northeast Forestry University",
        "is_985": False, "is_211": True,
        "base_url": "https://yz.nefu.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yz.nefu.edu.cn/"],
    },

    # --- Shanghai ---
    "dhu": {
        "name": "Donghua University",
        "is_985": False, "is_211": True,
        "base_url": "https://gs.dhu.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://gs.dhu.edu.cn/"],
    },
    "sufe": {
        "name": "Shanghai University of Finance and Economics",
        "is_985": False, "is_211": True,
        "base_url": "https://gs.sufe.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://gs.sufe.edu.cn/"],
    },
    "shu": {
        "name": "Shanghai University",
        "is_985": False, "is_211": True,
        "base_url": "https://yjs.shu.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yjs.shu.edu.cn/"],
    },
    "shisu": {
        "name": "Shanghai International Studies University",
        "is_985": False, "is_211": True,
        "base_url": "https://graduate.shisu.edu.cn",
        "ssl_verify": True,
        "search_urls": ["https://graduate.shisu.edu.cn/"],
    },
    "ecust": {
        "name": "East China University of Science and Technology",
        "is_985": False, "is_211": True,
        "base_url": "https://gschool.ecust.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://gschool.ecust.edu.cn/"],
    },

    # --- Jiangsu ---
    "nuaa": {
        "name": "Nanjing University of Aeronautics and Astronautics",
        "is_985": False, "is_211": True,
        "base_url": "http://yzsb.nuaa.edu.cn",
        "ssl_verify": False,
        "search_urls": ["http://yzsb.nuaa.edu.cn/"],
    },
    "njust": {
        "name": "Nanjing University of Science and Technology",
        "is_985": False, "is_211": True,
        "base_url": "https://gs.njust.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://gs.njust.edu.cn/"],
    },
    "hhu": {
        "name": "Hohai University",
        "is_985": False, "is_211": True,
        "base_url": "https://gs.hhu.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://gs.hhu.edu.cn/"],
    },
    "cumt": {
        "name": "China University of Mining and Technology",
        "is_985": False, "is_211": True,
        "base_url": "https://yz.cumt.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yz.cumt.edu.cn/"],
    },
    "njnu": {
        "name": "Nanjing Normal University",
        "is_985": False, "is_211": True,
        "base_url": "https://yz.njnu.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yz.njnu.edu.cn/"],
    },
    "yzu": {
        "name": "Yangzhou University",
        "is_985": False, "is_211": True,
        "base_url": "https://yjsc.yzu.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yjsc.yzu.edu.cn/"],
    },
    "ujs": {
        "name": "Jiangsu University",
        "is_985": False, "is_211": True,
        "base_url": "https://yz.ujs.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yz.ujs.edu.cn/"],
    },
    "njmu": {
        "name": "Nanjing Medical University",
        "is_985": False, "is_211": True,
        "base_url": "https://yjsy.njmu.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yjsy.njmu.edu.cn/"],
    },
    "njau": {
        "name": "Nanjing Agricultural University",
        "is_985": False, "is_211": True,
        "base_url": "https://yjs.njau.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yjs.njau.edu.cn/"],
    },
    "suda": {
        "name": "Soochow University",
        "is_985": False, "is_211": True,
        "base_url": "https://yjs.suda.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yjs.suda.edu.cn/"],
    },

    # --- Anhui ---
    "ahu": {
        "name": "Anhui University",
        "is_985": False, "is_211": True,
        "base_url": "https://yz.ahu.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yz.ahu.edu.cn/"],
        "headers": {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9",
            "Referer": "https://www.ahu.edu.cn/",
        },
    },
    "hfut": {
        "name": "Hefei University of Technology",
        "is_985": False, "is_211": True,
        "base_url": "https://yjszs.hfut.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yjszs.hfut.edu.cn/"],
    },

    # --- Fujian ---
    "fzu": {
        "name": "Fuzhou University",
        "is_985": False, "is_211": True,
        "base_url": "https://yjsy.fzu.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yjsy.fzu.edu.cn/"],
    },

    # --- Jiangxi ---
    "ncu": {
        "name": "Nanchang University",
        "is_985": False, "is_211": True,
        "base_url": "https://yjsy.ncu.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yjsy.ncu.edu.cn/"],
    },

    # --- Shandong ---
    "sdust": {
        "name": "Shandong University of Science and Technology",
        "is_985": False, "is_211": True,
        "base_url": "https://yjsy.sdust.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yjsy.sdust.edu.cn/"],
    },
    "upc": {
        "name": "China University of Petroleum (East China)",
        "is_985": False, "is_211": True,
        "base_url": "https://yz.upc.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yz.upc.edu.cn/"],
    },

    # --- Henan ---
    "zzu": {
        "name": "Zhengzhou University",
        "is_985": False, "is_211": True,
        "base_url": "https://gs.zzu.edu.cn",
        "ssl_verify": True,
        "search_urls": ["https://gs.zzu.edu.cn/"],
    },

    # --- Hubei ---
    "hzau": {
        "name": "Huazhong Agricultural University",
        "is_985": False, "is_211": True,
        "base_url": "https://yjs.hzau.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yjs.hzau.edu.cn/"],
    },
    "zuel": {
        "name": "Zhongnan University of Economics and Law",
        "is_985": False, "is_211": True,
        "base_url": "http://yzb.zuel.edu.cn",
        "ssl_verify": False,
        "search_urls": ["http://yzb.zuel.edu.cn/"],
    },
    "whut": {
        "name": "Wuhan University of Technology",
        "is_985": False, "is_211": True,
        "base_url": "https://gs.whut.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://gs.whut.edu.cn/"],
    },
    "cug": {
        "name": "China University of Geosciences (Wuhan)",
        "is_985": False, "is_211": True,
        "base_url": "http://yz.cug.edu.cn",
        "ssl_verify": False,
        "search_urls": ["http://yz.cug.edu.cn/"],
    },

    # --- Hunan ---
    "hunnu": {
        "name": "Hunan Normal University",
        "is_985": False, "is_211": True,
        "base_url": "https://yjsc.hunnu.edu.cn",
        "ssl_verify": True,
        "search_urls": ["https://yjsc.hunnu.edu.cn/"],
    },

    # --- Guangdong ---
    "jnu": {
        "name": "Jinan University",
        "is_985": False, "is_211": True,
        "base_url": "https://yz.jnu.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yz.jnu.edu.cn/"],
    },

    # --- Guangxi ---
    "gxu": {
        "name": "Guangxi University",
        "is_985": False, "is_211": True,
        "base_url": "https://yjs.gxu.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yjs.gxu.edu.cn/"],
    },

    # --- Sichuan / Chongqing ---
    "swjtu": {
        "name": "Southwest Jiaotong University",
        "is_985": False, "is_211": True,
        "base_url": "https://yz.swjtu.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yz.swjtu.edu.cn/"],
    },
    "swu": {
        "name": "Southwest University",
        "is_985": False, "is_211": True,
        "base_url": "https://yz.swu.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yz.swu.edu.cn/"],
    },
    "swufe": {
        "name": "Southwestern University of Finance and Economics",
        "is_985": False, "is_211": True,
        "base_url": "https://yz.swufe.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yz.swufe.edu.cn/"],
    },
    "cqmu": {
        "name": "Chongqing Medical University",
        "is_985": False, "is_211": True,
        "base_url": "https://yjsy.cqmu.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yjsy.cqmu.edu.cn/"],
    },

    # --- Guizhou ---
    "gzu": {
        "name": "Guizhou University",
        "is_985": False, "is_211": True,
        "base_url": "https://gs.gzu.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://gs.gzu.edu.cn/"],
    },

    # --- Shaanxi ---
    "nwu": {
        "name": "Northwest University",
        "is_985": False, "is_211": True,
        "base_url": "https://yjs.nwu.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yjs.nwu.edu.cn/"],
    },
    "xidian": {
        "name": "Xidian University",
        "is_985": False, "is_211": True,
        "base_url": "https://yjsb.xidian.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yjsb.xidian.edu.cn/"],
    },
    "chd": {
        "name": "Chang'an University",
        "is_985": False, "is_211": True,
        "base_url": "https://yjsb.chd.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yjsb.chd.edu.cn/"],
    },
    "snnu": {
        "name": "Shaanxi Normal University",
        "is_985": False, "is_211": True,
        "base_url": "https://yz.snnu.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yz.snnu.edu.cn/"],
    },
    "xauat": {
        "name": "Xi'an University of Architecture and Technology",
        "is_985": False, "is_211": True,
        "base_url": "https://yzb.xauat.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yzb.xauat.edu.cn/"],
    },

    # --- Gansu ---
    "nwnu": {
        "name": "Northwest Normal University",
        "is_985": False, "is_211": True,
        "base_url": "https://yjsy.nwnu.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yjsy.nwnu.edu.cn/"],
        "headers": {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9",
            "Referer": "https://www.nwnu.edu.cn/",
        },
    },

    # --- Xinjiang ---
    "shzu": {
        "name": "Shihezi University",
        "is_985": False, "is_211": True,
        "base_url": "https://yjsy.shzu.edu.cn",
        "ssl_verify": False,
        "search_urls": ["https://yjsy.shzu.edu.cn/"],
    },
}  # 77 entries

# Merge into single registry
SCHOOL_REGISTRY = {**_985, **_211_only}

# ---------------------------------------------------------------------------
# Keyword sets for notice type classification
# ---------------------------------------------------------------------------
KEYWORDS = {
    "summer": [
        "summer camp", "summer school", "summer program",
        "\u590f\u4ee4\u8425", "\u6691\u671f\u5b66\u6821",
        "\u66b4\u671f\u8425", "\u590f\u5b63\u5b66\u6821",
        "\u590f\u5b63\u8425", "\u62db\u52df",
    ],
    "winter": [
        "winter camp", "winter school", "winter program",
        "\u51ac\u4ee4\u8425", "\u5bd2\u5047\u5b66\u6821",
        "\u51ac\u5b63\u5b66\u6821",
    ],
    "exempt": [
        "\u4fdd\u7814", "\u63a8\u514d", "\u63a8\u8350\u514d\u8bd5",
        "\u63a5\u6536\u63a8\u514d", "\u63a5\u6536\u5916\u6821",
        "\u590f\u4ee4\u8425\u5f55\u53d6", "\u4f18\u79c0\u8425\u5458",
        "baoyan", "tuimian",
    ],
}
