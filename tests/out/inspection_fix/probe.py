import pythoncom
from win32com.client import VARIANT
dim = typed(doc.Parameter('D2@Sketch2'), 'IDimension')
names = list(doc.GetConfigurationNames())
res = {"names": names}
def tryit(label, fn):
    try:
        res[label] = fn()
    except Exception as e:
        res[label] = "ERR " + repr(e)
tryit("all_none", lambda: dim.GetSystemValue3(C.swAllConfiguration, None))
tryit("spec_bstr", lambda: dim.GetSystemValue3(C.swSpecifyConfiguration, VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_BSTR, names)))
tryit("spec_var", lambda: dim.GetSystemValue3(C.swSpecifyConfiguration, VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_VARIANT, names)))
tryit("spec_one", lambda: dim.GetSystemValue3(C.swSpecifyConfiguration, VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_BSTR, [names[0]])))
result = res
