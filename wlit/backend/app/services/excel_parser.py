"""
엑셀 파일 파싱 유틸리티
auto_mach 프로젝트의 excel_loader.py를 참고하여 작성
"""
import openpyxl
import zipfile
try:
    import xlrd
    XLRD_AVAILABLE = True
except ImportError:
    XLRD_AVAILABLE = False
from io import BytesIO
from typing import List, Dict, Optional, Tuple
import re
import os
import logging
try:
    from bs4 import BeautifulSoup
    BS4_AVAILABLE = True
except ImportError:
    BS4_AVAILABLE = False

logger = logging.getLogger(__name__)


class ExcelParser:
    """엑셀 파일 파싱 클래스"""
    
    def __init__(self, file_content: bytes, filename: str = None):
        """
        Args:
            file_content: 엑셀 파일의 바이트 데이터
            filename: 파일명 (확장자 확인용, 선택사항)
        """
        self.file_content = file_content
        self.filename = filename
        self.workbook = None
        self.sheet = None
        
    def load(self) -> bool:
        """엑셀 파일 로드 (.xlsx 및 .xls 지원)"""
        try:
            excel_file = BytesIO(self.file_content)
            
            # 파일 확장자 확인 (파일명이 있는 경우)
            file_ext = None
            if self.filename:
                file_ext = os.path.splitext(self.filename)[1].lower()
            
            # 파일 내용 확인 (처음 100바이트)
            excel_file.seek(0)
            file_content_start = excel_file.read(100)
            excel_file.seek(0)
            file_signature = file_content_start[:8]
            
            # HTML 파일 감지 및 변환 시도
            # OLE2 시그니처나 ZIP 시그니처가 없을 때만 HTML 체크
            is_html = False
            html_content = None
            if file_signature[:8] != b'\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1' and file_signature[:2] != b'PK':
                try:
                    # 전체 파일 내용 읽기 (HTML인 경우)
                    excel_file.seek(0)
                    full_content = excel_file.read()
                    excel_file.seek(0)
                    
                    file_content_str = full_content.decode('utf-8', errors='ignore').lower()
                    # HTML 태그가 명확하게 있는 경우만 HTML로 판단
                    html_indicators = ['<!doctype', '<html', '<meta', '<head', '<body', '<script', '<style']
                    if any(indicator in file_content_str[:200] for indicator in html_indicators):
                        is_html = True
                        html_content = full_content.decode('utf-8', errors='ignore')
                except:
                    pass
            
            if is_html:
                # HTML에서 테이블 데이터 추출 시도
                if BS4_AVAILABLE and html_content:
                    try:
                        logger.info("HTML 파일에서 테이블 데이터 추출 시도...")
                        self.workbook = self._convert_html_to_openpyxl(html_content)
                        self.sheet = self.workbook.active
                        logger.info("HTML 파일 변환 성공")
                        return True
                    except Exception as e:
                        logger.error(f"HTML 변환 실패: {str(e)}")
                        raise ValueError(f"HTML 파일에서 엑셀 데이터를 추출할 수 없습니다. Excel에서 파일을 열어서 '다른 이름으로 저장' → 'Excel 통합 문서(.xlsx)'로 저장해주세요. 오류: {str(e)}")
                else:
                    if not BS4_AVAILABLE:
                        raise ValueError("HTML 파일을 처리하려면 beautifulsoup4가 필요합니다. pip install beautifulsoup4를 실행하거나, Excel에서 파일을 열어서 '다른 이름으로 저장' → 'Excel 통합 문서(.xlsx)'로 저장해주세요.")
                    raise ValueError("파일이 HTML 형식입니다. 엑셀 파일을 업로드해주세요. 브라우저에서 다운로드한 파일이 아닌 원본 엑셀 파일을 사용하세요. Excel에서 파일을 열어서 '다른 이름으로 저장' → 'Excel 통합 문서(.xlsx)'로 저장해주세요.")
            
            # 텍스트 파일 감지 (XML이지만 엑셀이 아닌 경우)
            try:
                text_content = file_content_start.decode('utf-8', errors='ignore')
                if text_content.startswith('<?xml') and 'spreadsheetml' not in text_content and 'office' not in text_content.lower():
                    raise ValueError("파일이 일반 XML 형식입니다. 엑셀 파일(.xlsx 또는 .xls)을 업로드해주세요.")
            except:
                pass
            
            # .xls 파일 (OLE2 형식) - 먼저 확인 (확장자 또는 시그니처)
            # OLE2 시그니처: D0 CF 11 E0 A1 B1 1A E1
            is_xls = False
            if file_ext == '.xls' or file_signature[:8] == b'\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1':
                is_xls = True
                if not XLRD_AVAILABLE:
                    raise ValueError("구버전 엑셀 파일(.xls)을 읽으려면 xlrd 라이브러리가 필요합니다. pip install xlrd==1.2.0을 실행하세요.")
                
                try:
                    # xlrd는 파일 경로나 파일 객체를 필요로 하므로 임시 파일 사용
                    import tempfile
                    with tempfile.NamedTemporaryFile(delete=False, suffix='.xls') as tmp_file:
                        tmp_file.write(self.file_content)
                        tmp_path = tmp_file.name
                    
                    try:
                        xlrd_book = xlrd.open_workbook(tmp_path)
                        # openpyxl 형식으로 변환
                        self.workbook = self._convert_xls_to_openpyxl(xlrd_book)
                        self.sheet = self.workbook.active
                        return True
                    finally:
                        # 임시 파일 삭제
                        try:
                            if os.path.exists(tmp_path):
                                os.unlink(tmp_path)
                        except:
                            pass
                except Exception as e:
                    error_msg = str(e)
                    # HTML 파일 오류 감지
                    if 'meta' in error_msg.lower() or 'html' in error_msg.lower() or 'expected bof' in error_msg.lower():
                        raise ValueError("파일이 실제 엑셀 파일이 아닙니다. HTML 파일이거나 브라우저에서 다운로드한 파일일 수 있습니다. 원본 엑셀 파일을 Excel에서 직접 저장하여 업로드해주세요.")
                    raise ValueError(f"엑셀 파일(.xls) 읽기 실패: {error_msg}. 파일이 손상되었거나 지원하지 않는 형식일 수 있습니다.")
            
            # .xlsx 파일 (ZIP 기반) - PK 시그니처 확인
            if not is_xls and (file_signature[:2] == b'PK' or file_ext == '.xlsx'):
                try:
                    self.workbook = openpyxl.load_workbook(excel_file, data_only=True)
                    self.sheet = self.workbook.active
                    return True
                except zipfile.BadZipFile:
                    raise ValueError("파일이 손상되었거나 올바른 엑셀 파일이 아닙니다. 파일을 다시 저장해주세요.")
                except Exception as e:
                    error_msg = str(e)
                    if "not a zip file" in error_msg.lower() or "badzipfile" in error_msg.lower():
                        # .xls 파일을 .xlsx로 잘못 인식한 경우
                        if file_ext == '.xls':
                            raise ValueError("파일 확장자가 .xls인데 내용이 손상되었습니다. Excel에서 파일을 다시 저장해주세요.")
                        raise ValueError("파일이 손상되었거나 올바른 엑셀 파일이 아닙니다. .xlsx 파일을 다시 저장해주세요.")
                    raise ValueError(f"엑셀 파일(.xlsx) 읽기 실패: {error_msg}")
            
            # 파일 시그니처가 맞지 않으면 확장자 기반으로 재시도
            if file_ext == '.xls' and not is_xls:
                # .xls 파일인데 시그니처가 없으면 xlrd로 시도
                if XLRD_AVAILABLE:
                    try:
                        import tempfile
                        with tempfile.NamedTemporaryFile(delete=False, suffix='.xls') as tmp_file:
                            tmp_file.write(self.file_content)
                            tmp_path = tmp_file.name
                        
                        try:
                            xlrd_book = xlrd.open_workbook(tmp_path)
                            self.workbook = self._convert_xls_to_openpyxl(xlrd_book)
                            self.sheet = self.workbook.active
                            return True
                        finally:
                            try:
                                if os.path.exists(tmp_path):
                                    os.unlink(tmp_path)
                            except:
                                pass
                    except Exception as e:
                        error_msg = str(e)
                        if 'meta' in error_msg.lower() or 'html' in error_msg.lower() or 'expected bof' in error_msg.lower():
                            raise ValueError("파일이 실제 엑셀 파일이 아닙니다. HTML 파일이거나 브라우저에서 다운로드한 파일일 수 있습니다. 원본 엑셀 파일을 Excel에서 직접 저장하여 업로드해주세요.")
                        raise ValueError(f"엑셀 파일(.xls) 읽기 실패: {error_msg}")
            
            # 마지막으로 openpyxl로 시도 (일부 엑셀 파일은 시그니처가 다를 수 있음)
            try:
                excel_file.seek(0)
                self.workbook = openpyxl.load_workbook(excel_file, data_only=True)
                self.sheet = self.workbook.active
                return True
            except Exception as e:
                error_msg = str(e)
                if "not a zip file" in error_msg.lower() or "badzipfile" in error_msg.lower():
                    if file_ext == '.xls':
                        raise ValueError("파일 확장자가 .xls인데 내용이 손상되었거나 지원하지 않는 형식입니다. Excel에서 파일을 다시 저장해주세요.")
                    raise ValueError("파일이 손상되었거나 올바른 엑셀 파일이 아닙니다.")
                raise ValueError(f"지원하지 않는 파일 형식입니다. .xlsx 또는 .xls 파일만 업로드 가능합니다. 오류: {error_msg}")
        except ValueError:
            raise
        except Exception as e:
            raise ValueError(f"엑셀 파일 읽기 실패: {str(e)}")
    
    def _convert_xls_to_openpyxl(self, xlrd_book):
        """xlrd 워크북을 openpyxl 형식으로 변환"""
        from openpyxl import Workbook
        
        wb = Workbook()
        ws = wb.active
        
        for sheet_idx, xlrd_sheet in enumerate(xlrd_book.sheets()):
            if sheet_idx > 0:
                ws = wb.create_sheet(title=xlrd_sheet.name)
            else:
                ws.title = xlrd_sheet.name
            
            for row_idx in range(xlrd_sheet.nrows):
                row_values = []
                for col_idx in range(xlrd_sheet.ncols):
                    cell_value = xlrd_sheet.cell_value(row_idx, col_idx)
                    # xlrd의 날짜 타입 처리
                    if xlrd_sheet.cell_type(row_idx, col_idx) == xlrd.XL_CELL_DATE:
                        from datetime import datetime
                        try:
                            date_tuple = xlrd.xldate_as_tuple(cell_value, xlrd_book.datemode)
                            cell_value = datetime(*date_tuple).strftime('%Y-%m-%d')
                        except:
                            pass
                    row_values.append(cell_value)
                ws.append(row_values)
        
        return wb
    
    def _convert_html_to_openpyxl(self, html_content: str):
        """HTML 파일에서 테이블 데이터를 추출하여 openpyxl 워크북으로 변환"""
        from openpyxl import Workbook
        
        if not BS4_AVAILABLE:
            raise ValueError("beautifulsoup4가 필요합니다")
        
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # 모든 테이블 찾기
        tables = soup.find_all('table')
        if not tables:
            raise ValueError("HTML 파일에 테이블이 없습니다")
        
        wb = Workbook()
        ws = wb.active
        ws.title = "Sheet1"
        
        # 첫 번째 테이블 사용
        table = tables[0]
        
        # 테이블의 모든 행 처리
        rows = table.find_all('tr')
        for row in rows:
            cells = row.find_all(['td', 'th'])
            row_values = []
            for cell in cells:
                # 셀 내용 추출 (텍스트만)
                cell_text = cell.get_text(strip=True)
                # 숫자로 변환 가능하면 숫자로 변환
                try:
                    # 정수로 변환 시도
                    if '.' in cell_text:
                        cell_value = float(cell_text)
                    else:
                        cell_value = int(cell_text)
                except ValueError:
                    cell_value = cell_text
                row_values.append(cell_value)
            
            if row_values:  # 빈 행 제외
                ws.append(row_values)
        
        return wb
    
    def get_header_row(self) -> List[str]:
        """헤더 행 가져오기"""
        if not self.sheet:
            return []
        return [str(cell.value).strip() if cell.value else "" for cell in self.sheet[1]]
    
    def find_column_index(self, header_row: List[str], column_names: List[str]) -> Optional[int]:
        """
        컬럼 인덱스 찾기 (유연한 매칭 - auto_mach 스타일)
        
        Args:
            header_row: 헤더 행 리스트
            column_names: 찾을 컬럼 이름들 (우선순위 순)
        """
        if not header_row:
            return None
        
        header_lower = [h.lower().strip() if h else "" for h in header_row]
        
        # 정확한 매칭 우선
        for col_name in column_names:
            col_lower = col_name.lower().strip()
            for idx, header in enumerate(header_lower):
                if header == col_lower:
                    return idx
        
        # 부분 매칭
        for col_name in column_names:
            col_lower = col_name.lower().strip()
            for idx, header in enumerate(header_lower):
                if col_lower in header or header in col_lower:
                    return idx
        
        return None
    
    def safe_str(self, value) -> str:
        """안전한 문자열 변환"""
        if value is None:
            return ""
        if isinstance(value, (int, float)):
            # 숫자는 문자열로 변환하되, 소수점 제거 (정수인 경우)
            if isinstance(value, float) and value.is_integer():
                return str(int(value))
            return str(value)
        return str(value).strip()
    
    def safe_int(self, value) -> int:
        """안전한 정수 변환"""
        if value is None or value == "":
            return 0
        
        try:
            if isinstance(value, str):
                # 문자열에서 숫자만 추출
                numbers = re.findall(r'\d+\.?\d*', value)
                if numbers:
                    return int(float(numbers[0]))
                return 0
            return int(float(value))
        except (ValueError, TypeError):
            return 0
    
    def parse_row(self, row: Tuple, column_indices: Dict[str, int]) -> Optional[Dict]:
        """
        행 데이터 파싱
        
        Args:
            row: 엑셀 행 데이터 튜플
            column_indices: 컬럼 인덱스 딕셔너리 (예: {"order_number": 0, "sku": 1})
        
        Returns:
            파싱된 데이터 딕셔너리 또는 None (빈 행인 경우)
        """
        try:
            # 튜플을 리스트로 변환 (인덱스 접근 안전성)
            row_list = list(row) if isinstance(row, tuple) else row
            
            # 안전한 인덱스 접근
            def safe_get(index, default_idx):
                idx = column_indices.get(index, default_idx)
                if idx < len(row_list):
                    return row_list[idx]
                return None
            
            order_number = self.safe_str(safe_get("order_number", 0))
            sku_barcode = self.safe_str(safe_get("sku", 1))
            product_name = self.safe_str(safe_get("product_name", 2))
            option_name = self.safe_str(safe_get("option_name", None)) or None  # 옵션명 (선택사항)
            location = self.safe_str(safe_get("location", 3))
            quantity = self.safe_int(safe_get("quantity", 4))
            
            # 빈 행 체크
            if not any([order_number, sku_barcode, location]):
                return None
            
            return {
                "order_number": order_number,
                "sku_barcode": sku_barcode,
                "product_name": product_name,
                "option_name": option_name if option_name else None,
                "location": location,
                "quantity": quantity
            }
        except (IndexError, KeyError, TypeError) as e:
            return None
    
    def validate_data(self, data: Dict) -> Tuple[bool, Optional[str]]:
        """
        데이터 검증
        
        Returns:
            (is_valid, error_message)
        """
        if not data.get("order_number"):
            return False, "주문번호가 없습니다"
        if not data.get("sku_barcode"):
            return False, "SKU바코드가 없습니다"
        if not data.get("location"):
            return False, "로케이션이 없습니다"
        if data.get("quantity", 0) <= 0:
            return False, f"수량이 0 이하입니다 ({data.get('quantity')})"
        
        return True, None
