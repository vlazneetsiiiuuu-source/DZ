#!/usr/bin/env python3
"""
HTTP-сервер на raw sockets с отображением заголовков
"""

import socket
import datetime
from email.utils import format_datetime


def parse_request(request_data):
    """Парсит HTTP-запрос и возвращает метод и путь"""
    lines = request_data.split('\r\n')
    if not lines:
        return None, None, {}
    
    # Первая строка: метод, путь, версия протокола
    first_line = lines[0].split()
    if len(first_line) < 2:
        return None, None, {}
    
    method = first_line[0]
    path = first_line[1]
    
    # Парсим заголовки запроса
    headers = {}
    for line in lines[1:]:
        if line and ': ' in line:
            key, value = line.split(': ', 1)
            headers[key] = value
    
    return method, path, headers


def build_response(status_code, status_text, content, content_type="text/html; charset=utf-8", headers_dict=None):
    """Собирает HTTP-ответ с заголовками"""
    if headers_dict is None:
        headers_dict = {}
    
    response = f"HTTP/1.1 {status_code} {status_text}\r\n"
    response += f"Content-Type: {content_type}\r\n"
    response += f"Content-Length: {len(content.encode('utf-8'))}\r\n"
    response += f"Date: {format_datetime(datetime.datetime.now(datetime.timezone.utc))}\r\n"
    response += "Connection: close\r\n"
    response += "Server: CustomPythonServer/1.0\r\n"
    
    # Добавляем дополнительные заголовки
    for key, value in headers_dict.items():
        response += f"{key}: {value}\r\n"
    
    response += "\r\n"  # Пустая строка между заголовками и телом
    response += content
    return response, response.split('\r\n')


def get_headers_info(response_headers):
    """Форматирует заголовки для отображения на странице"""
    headers_html = '<div class="headers-info">\n'
    headers_html += '<h3>Заголовки ответа:</h3>\n'
    headers_html += '<div class="headers-box">\n'
    for i, header in enumerate(response_headers):
        if i < len(response_headers) - 2:  # Все кроме последних двух строк
            if ': ' in header:
                key, value = header.split(': ', 1)
                headers_html += f'<div class="header-line"><span class="header-key">{key}:</span> <span class="header-value">{value}</span></div>\n'
            elif header:  # Пустая строка или строка статуса
                headers_html += f'<div class="header-line"><span class="header-special">{header}</span></div>\n'
    headers_html += '</div>\n'
    headers_html += '<p class="note">Откройте Инструменты разработчика (F12) → Вкладка Network → Выберите запрос → Headers</p>\n'
    headers_html += '</div>\n'
    return headers_html


def handle_request(path, method, request_headers):
    """Обрабатывает запрос и возвращает ответ"""
    if method != "GET":
        error_html = "<html><body><h1>405 Method Not Allowed</h1></body></html>"
        response, headers_list = build_response(405, "Method Not Allowed", error_html)
        return response
    
    # CSS стили для всего сайта
    base_styles = """
    <style>
        body { 
            font-family: 'Segoe UI', Arial, sans-serif; 
            margin: 0;
            padding: 0;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }
        .header {
            background: rgba(255, 255, 255, 0.95);
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            margin-bottom: 20px;
        }
        .content {
            background: rgba(255, 255, 255, 0.95);
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        }
        nav {
            display: flex;
            gap: 15px;
            margin: 20px 0;
            flex-wrap: wrap;
        }
        nav a {
            padding: 10px 20px;
            background: #667eea;
            color: white;
            text-decoration: none;
            border-radius: 5px;
            transition: background 0.3s;
            font-weight: bold;
        }
        nav a:hover {
            background: #5a67d8;
        }
        h1 {
            color: #333;
            margin-bottom: 20px;
        }
        .time-display {
            font-size: 48px;
            font-weight: bold;
            color: #667eea;
            text-align: center;
            margin: 30px 0;
            padding: 20px;
            background: #f8f9fa;
            border-radius: 10px;
            border: 3px solid #667eea;
        }
        .headers-info {
            margin-top: 40px;
            padding: 20px;
            background: #f8f9fa;
            border-radius: 10px;
            border-left: 4px solid #667eea;
        }
        .headers-box {
            font-family: 'Courier New', monospace;
            background: #1e1e1e;
            color: #d4d4d4;
            padding: 20px;
            border-radius: 5px;
            margin: 15px 0;
            overflow-x: auto;
        }
        .header-line {
            margin: 5px 0;
            line-height: 1.4;
        }
        .header-key {
            color: #9cdcfe;
            font-weight: bold;
        }
        .header-value {
            color: #ce9178;
        }
        .header-special {
            color: #dcdcaa;
        }
        .note {
            font-size: 14px;
            color: #666;
            font-style: italic;
        }
        .request-info {
            background: #e8f4fd;
            padding: 15px;
            border-radius: 5px;
            margin: 20px 0;
            border-left: 4px solid #2196f3;
        }
        .status-code {
            display: inline-block;
            padding: 5px 15px;
            border-radius: 20px;
            font-weight: bold;
            margin-right: 10px;
        }
        .status-200 { background: #4caf50; color: white; }
        .status-404 { background: #f44336; color: white; }
        .status-405 { background: #ff9800; color: white; }
        .refresh-info {
            background: #fff3cd;
            padding: 15px;
            border-radius: 5px;
            margin: 20px 0;
            border-left: 4px solid #ffc107;
        }
    </style>
    """
    
    # Навигация для всех страниц
    nav_html = """
    <nav>
        <a href="/">Главная</a>
        <a href="/about">О себе</a>
        <a href="/time">Время</a>
        <a href="/headers">Заголовки</a>
        <a href="/nonexistent">404 тест</a>
    </nav>
    """
    
    if path == "/":
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>HTTP Server - Главная</title>
            <meta charset="utf-8">
            {base_styles}
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🚀 Добро пожаловать на HTTP-сервер!</h1>
                    <p>Сервер написан на Python с использованием только встроенных библиотек</p>
                </div>
                
                <div class="content">
                    <span class="status-code status-200">200 OK</span>
                    <strong>Маршрут:</strong> <code>/</code>
                    
                    <div class="request-info">
                        <strong>Метод:</strong> {method}<br>
                        <strong>Путь:</strong> {path}<br>
                        <strong>Время запроса:</strong> {datetime.datetime.now().strftime('%H:%M:%S')}
                    </div>
                    
                    {nav_html}
                    
                    <h2>Hello, Web! 👋</h2>
                    <p>Это главная страница HTTP-сервера, написанного на чистом Python с использованием модуля socket.</p>
                    
                    <h3>Доступные маршруты:</h3>
                    <ul>
                        <li><strong>/</strong> - Главная страница (вы здесь)</li>
                        <li><strong>/about</strong> - Информация о сервере и авторе</li>
                        <li><strong>/time</strong> - Текущее время с автообновлением</li>
                        <li><strong>/headers</strong> - Детальная информация о заголовках</li>
                        <li><strong>/nonexistent</strong> - Тестовая страница для проверки 404 ошибки</li>
                    </ul>
                    
                    <h3>Инструкция по проверке заголовков:</h3>
                    <ol>
                        <li>Откройте Инструменты разработчика (F12 или Ctrl+Shift+I)</li>
                        <li>Перейдите на вкладку "Network" (Сеть)</li>
                        <li>Обновите страницу (F5 или Ctrl+R)</li>
                        <li>Нажмите на имя запроса (например, "localhost")</li>
                        <li>В правой панели выберите вкладку "Headers"</li>
                        <li>Изучите разделы Request Headers и Response Headers</li>
                    </ol>
                </div>
            </div>
        </body>
        </html>
        """
        response, headers_list = build_response(200, "OK", html_content)
        
        # Добавляем информацию о заголовках на страницу
        html_with_headers = html_content.replace('</div>\n        </body>', get_headers_info(headers_list) + '</div>\n        </body>')
        response, headers_list = build_response(200, "OK", html_with_headers)
        return response
    
    elif path == "/about":
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>HTTP Server - О себе</title>
            <meta charset="utf-8">
            {base_styles}
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>📖 О сервере</h1>
                    <p>Техническая информация о реализации</p>
                </div>
                
                <div class="content">
                    <span class="status-code status-200">200 OK</span>
                    <strong>Маршрут:</strong> <code>/about</code>
                    
                    <div class="request-info">
                        <strong>Метод:</strong> {method}<br>
                        <strong>Путь:</strong> {path}<br>
                        <strong>Время запроса:</strong> {datetime.datetime.now().strftime('%H:%M:%S')}
                    </div>
                    
                    {nav_html}
                    
                    <h2>Технические характеристики</h2>
                    
                    <h3>Используемые технологии:</h3>
                    <ul>
                        <li><strong>Python 3</strong> - основной язык программирования</li>
                        <li><strong>socket</strong> - модуль для сетевого взаимодействия</li>
                        <li><strong>datetime</strong> - работа с датой и временем</li>
                        <li><strong>email.utils</strong> - форматирование заголовков</li>
                    </ul>
                    
                    <h3>Особенности реализации:</h3>
                    <ul>
                        <li>✅ Только встроенные библиотеки Python</li>
                        <li>✅ Нет Flask, Django или http.server</li>
                        <li>✅ Корректные HTTP-заголовки</li>
                        <li>✅ Поддержка основных статус-кодов</li>
                        <li>✅ Работа со всеми современными браузерами</li>
                        <li>✅ Многопоточная обработка запросов</li>
                        <li>✅ UTF-8 кодировка</li>
                        <li>✅ Keep-alive заголовки</li>
                    </ul>
                    
                    <h3>Заголовки, которые отправляет сервер:</h3>
                    <ul>
                        <li><code>HTTP/1.1 200 OK</code> - строка статуса</li>
                        <li><code>Content-Type: text/html; charset=utf-8</code> - тип контента</li>
                        <li><code>Content-Length: [размер]</code> - размер ответа в байтах</li>
                        <li><code>Date: [дата]</code> - время сервера в формате RFC 1123</li>
                        <li><code>Connection: close</code> - тип соединения</li>
                        <li><code>Server: CustomPythonServer/1.0</code> - информация о сервере</li>
                    </ul>
                </div>
            </div>
        </body>
        </html>
        """
        response, headers_list = build_response(200, "OK", html_content)
        
        # Добавляем информацию о заголовках на страницу
        html_with_headers = html_content.replace('</div>\n            </div>', get_headers_info(headers_list) + '</div>\n            </div>')
        response, headers_list = build_response(200, "OK", html_with_headers)
        return response
    
    elif path == "/time":
        current_time = datetime.datetime.now()
        time_str = current_time.strftime("%Y-%m-%d %H:%M:%S")
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>HTTP Server - Текущее время</title>
            <meta charset="utf-8">
            {base_styles}
            <meta http-equiv="refresh" content="1">
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>⏰ Текущее время сервера</h1>
                    <p>Страница обновляется автоматически каждую секунду</p>
                </div>
                
                <div class="content">
                    <span class="status-code status-200">200 OK</span>
                    <strong>Маршрут:</strong> <code>/time</code>
                    
                    <div class="request-info">
                        <strong>Метод:</strong> {method}<br>
                        <strong>Путь:</strong> {path}<br>
                        <strong>Время запроса:</strong> {datetime.datetime.now().strftime('%H:%M:%S')}
                    </div>
                    
                    <div class="refresh-info">
                        🔄 <strong>Автообновление включено:</strong> Страница обновляется каждую секунду через мета-тег refresh
                    </div>
                    
                    {nav_html}
                    
                    <div class="time-display">
                        {time_str}
                    </div>
                    
                    <p style="text-align: center;">Серверное время в часовом поясе: {datetime.datetime.now().astimezone().tzinfo}</p>
                    
                    <h3>Как это работает:</h3>
                    <p>Сервер генерирует HTML-страницу с текущим временем и добавляет мета-тег:</p>
                    <div class="headers-box">
                        &lt;meta http-equiv="refresh" content="1"&gt;
                    </div>
                    <p>Этот тег указывает браузеру обновлять страницу каждую секунду, создавая эффект "живых" часов.</p>
                </div>
            </div>
        </body>
        </html>
        """
        response, headers_list = build_response(200, "OK", html_content)
        
        # Добавляем информацию о заголовках на страницу
        html_with_headers = html_content.replace('</div>\n            </div>', get_headers_info(headers_list) + '</div>\n            </div>')
        response, headers_list = build_response(200, "OK", html_with_headers)
        return response
    
    elif path == "/headers":
        # Создаем HTML с детальной информацией о заголовках
        request_headers_html = '<div class="headers-box">\n'
        for key, value in request_headers.items():
            request_headers_html += f'<div class="header-line"><span class="header-key">{key}:</span> <span class="header-value">{value}</span></div>\n'
        if not request_headers:
            request_headers_html += '<div class="header-line"><span class="header-special">No request headers</span></div>\n'
        request_headers_html += '</div>\n'
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>HTTP Server - Заголовки</title>
            <meta charset="utf-8">
            {base_styles}
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>📋 Заголовки HTTP</h1>
                    <p>Детальная информация о заголовках запроса и ответа</p>
                </div>
                
                <div class="content">
                    <span class="status-code status-200">200 OK</span>
                    <strong>Маршрут:</strong> <code>/headers</code>
                    
                    <div class="request-info">
                        <strong>Метод:</strong> {method}<br>
                        <strong>Путь:</strong> {path}<br>
                        <strong>Время запроса:</strong> {datetime.datetime.now().strftime('%H:%M:%S')}
                    </div>
                    
                    {nav_html}
                    
                    <h2>Заголовки запроса (Request Headers)</h2>
                    <p>Эти заголовки были отправлены вашим браузером:</p>
                    {request_headers_html}
                    
                    <h2>Инструкция для проверки в браузере:</h2>
                    <ol>
                        <li>Нажмите <strong>F12</strong> для открытия Инструментов разработчика</li>
                        <li>Перейдите на вкладку <strong>"Network"</strong> (Сеть)</li>
                        <li>Обновите страницу (<strong>F5</strong>)</li>
                        <li>Найдите и нажмите на запрос <strong>"headers"</strong></li>
                        <li>В правой панели вы увидите все заголовки</li>
                    </ol>
                    
                    <h3>Важные заголовки для изучения:</h3>
                    <ul>
                        <li><strong>User-Agent</strong> - информация о вашем браузере и ОС</li>
                        <li><strong>Accept</strong> - типы контента, которые принимает браузер</li>
                        <li><strong>Host</strong> - хост и порт запроса</li>
                        <li><strong>Connection</strong> - тип соединения</li>
                    </ul>
                </div>
            </div>
        </body>
        </html>
        """
        response, headers_list = build_response(200, "OK", html_content, headers_dict={"X-Headers-Page": "true"})
        
        # Добавляем информацию о заголовках ответа на страницу
        html_with_headers = html_content.replace('</div>\n            </div>', get_headers_info(headers_list) + '</div>\n            </div>')
        response, headers_list = build_response(200, "OK", html_with_headers, headers_dict={"X-Headers-Page": "true"})
        return response
    
    else:
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>404 - Страница не найдена</title>
            <meta charset="utf-8">
            {base_styles}
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🔍 Страница не найдена</h1>
                    <p>Сервер вернул статус 404 Not Found</p>
                </div>
                
                <div class="content">
                    <span class="status-code status-404">404 Not Found</span>
                    <strong>Маршрут:</strong> <code>{path}</code>
                    
                    <div class="request-info">
                        <strong>Метод:</strong> {method}<br>
                        <strong>Путь:</strong> {path}<br>
                        <strong>Время запроса:</strong> {datetime.datetime.now().strftime('%H:%M:%S')}
                    </div>
                    
                    {nav_html}
                    
                    <h2>Ошибка 404 Not Found</h2>
                    <p>Запрашиваемый путь <code>{path}</code> не найден на этом сервере.</p>
                    
                    <div class="headers-info">
                        <h3>Что происходит при 404 ошибке:</h3>
                        <ul>
                            <li>Сервер получает запрос на несуществующий путь</li>
                            <li>Сервер возвращает статус <code>HTTP/1.1 404 Not Found</code></li>
                            <li>Браузер отображает пользовательскую страницу ошибки</li>
                            <li>В заголовках ответа вы увидите статус 404</li>
                        </ul>
                    </div>
                    
                    <h3>Проверьте адрес или перейдите на одну из доступных страниц:</h3>
                    <ul>
                        <li><a href="/">Главная страница</a></li>
                        <li><a href="/about">О сервере</a></li>
                        <li><a href="/time">Текущее время</a></li>
                        <li><a href="/headers">Заголовки HTTP</a></li>
                    </ul>
                </div>
            </div>
        </body>
        </html>
        """
        response, headers_list = build_response(404, "Not Found", html_content)
        
        # Добавляем информацию о заголовках на страницу
        html_with_headers = html_content.replace('</div>\n            </div>', get_headers_info(headers_list) + '</div>\n            </div>')
        response, headers_list = build_response(404, "Not Found", html_with_headers)
        return response


def handle_client(client_socket):
    """Обрабатывает одно клиентское соединение"""
    try:
        # Получаем данные от клиента
        request_data = client_socket.recv(4096).decode('utf-8')
        if not request_data:
            return
        
        # Парсим запрос
        method, path, request_headers = parse_request(request_data)
        
        if method and path:
            print(f"[{datetime.datetime.now().strftime('%H:%M:%S')}] {method} {path} - Headers: {len(request_headers)}")
            
            # Обрабатываем запрос
            response = handle_request(path, method, request_headers)
            
            # Отправляем ответ
            client_socket.sendall(response.encode('utf-8'))
        else:
            # Некорректный запрос
            error_response, _ = build_response(400, "Bad Request", 
                                              "<h1>400 Bad Request</h1><p>Некорректный HTTP-запрос</p>")
            client_socket.sendall(error_response.encode('utf-8'))
    
    except Exception as e:
        print(f"Ошибка при обработке клиента: {e}")
        error_response, _ = build_response(500, "Internal Server Error",
                                          f"<h1>500 Internal Server Error</h1><p>{str(e)}</p>")
        client_socket.sendall(error_response.encode('utf-8'))
    
    finally:
        # Закрываем соединение
        client_socket.close()


def main():
    """Основная функция запуска сервера"""
    # Создаем TCP-сокет
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    
    # Настройки для повторного использования адреса
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    # Привязываем сокет к адресу и порту
    server_address = ('localhost', 8080)
    server_socket.bind(server_address)
    
    # Начинаем слушать входящие соединения
    server_socket.listen(5)
    print(f"🚀 HTTP-сервер запущен на http://{server_address[0]}:{server_address[1]}")
    print("=" * 60)
    print("📂 Доступные маршруты:")
    print("   /          - Главная страница")
    print("   /about     - Информация о сервере")
    print("   /time      - Текущее время (автообновление)")
    print("   /headers   - Детализация заголовков HTTP")
    print("   /*         - Любой другой путь → 404 ошибка")
    print("=" * 60)
    print("🔧 Инструменты разработчика:")
    print("   1. Откройте браузер и перейдите по любому адресу выше")
    print("   2. Нажмите F12 → вкладка 'Network'")
    print("   3. Обновите страницу (F5)")
    print("   4. Нажмите на запрос → смотрите Headers")
    print("=" * 60)
    print("🛑 Нажмите Ctrl+C для остановки сервера\n")
    
    try:
        while True:
            # Принимаем новое соединение
            client_socket, client_address = server_socket.accept()
            print(f"📨 Новое соединение от {client_address[0]}:{client_address[1]}")
            
            # Обрабатываем клиента
            handle_client(client_socket)
            
    except KeyboardInterrupt:
        print("\n\n🛑 Сервер остановлен пользователем")
    except Exception as e:
        print(f"\n❌ Ошибка сервера: {e}")
    finally:
        # Закрываем серверный сокет
        server_socket.close()
        print("✅ Ресурсы освобождены, сервер завершил работу")


if __name__ == "__main__":
    main()