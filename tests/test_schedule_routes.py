SWIM = {'name': 'Swim', 'minutes': 660, 'sound': 'Assembly'}


def library(client):
    return client.get('/api/library').get_json()


def save(client, name, calls, revision=None):
    return client.put(f'/api/schedules/{name}', json={'calls': calls, 'revision': revision})


def test_library_lists_schedules_and_sounds(client):
    data = library(client)
    assert list(data['schedules']) == ['Other', 'Test']
    assert data['schedules']['Test']['calls'][0] == {'name': 'Test Reveille', 'minutes': 420, 'sound': 'Reveille'}
    assert data['sounds']['FirstCall']['label'] == 'First Call'


def test_library_keeps_the_sounds_in_camp_order(client):
    assert list(library(client)['sounds'])[:3] == ['Reveille', 'FirstCall', 'Assembly']


def test_library_reports_an_unreadable_schedule_beside_the_good_ones(app, client):
    (app.config['DATA_DIR'] / 'schedules' / 'Broken.json').write_text('nope')
    schedules = library(client)['schedules']
    assert 'could not be read' in schedules['Broken']['problem']
    assert schedules['Test']['problem'] is None


def test_saving_the_schedule_in_use_takes_effect(client):
    from app.services.scheduler import bugle_scheduler
    revision = library(client)['schedules']['Test']['revision']
    response = save(client, 'Test', [SWIM], revision)
    assert response.status_code == 200
    assert [entry.name for entry in bugle_scheduler.get_schedule()] == ['Swim']
    assert library(client)['schedules']['Test']['revision'] == response.get_json()['revision']


def test_saving_another_schedule_does_not_put_it_in_use(client):
    revision = library(client)['schedules']['Other']['revision']
    status = save(client, 'Other', [SWIM], revision).get_json()['status']
    assert status['inUse'] == 'Test'


def test_saving_changes_the_version(client):
    before = client.get('/api/status').get_json()['version']
    save(client, 'New', [SWIM])
    assert client.get('/api/status').get_json()['version'] != before


def test_save_rejects_bad_input(client):
    assert client.put('/api/schedules/New', data='x').status_code == 400
    assert save(client, 'New', [{**SWIM, 'sound': 'Kazoo'}]).status_code == 400
    assert save(client, 'New', [SWIM, {**SWIM, 'name': 'Lunch'}]).status_code == 400
    assert 'New' not in library(client)['schedules']


def test_save_reports_a_conflict(client):
    assert save(client, 'Test', [SWIM], 'stale').status_code == 409
    assert save(client, 'Test', [SWIM]).status_code == 409


def test_use_and_delete(client):
    assert client.delete('/api/schedules/Test').status_code == 409
    assert client.post('/api/schedules/Other/use').get_json()['status']['inUse'] == 'Other'
    assert client.delete('/api/schedules/Test').status_code == 200
    assert list(library(client)['schedules']) == ['Other']


def test_missing_schedules_are_not_found(client):
    assert client.post('/api/schedules/Nope/use').status_code == 404
    assert client.delete('/api/schedules/Nope').status_code == 404
