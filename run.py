import sys
from streamlit.web import cli as stcli

if __name__ == '__main__':
    # Este comando diz pro Python: "Finja que eu digitei 'streamlit run main.py' no terminal"
    sys.argv = ["streamlit", "run", "main.py"]
    sys.exit(stcli.main())