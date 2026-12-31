import os

import testinfra.utils.ansible_runner

testinfra_hosts = testinfra.utils.ansible_runner.AnsibleRunner(
    os.environ['MOLECULE_INVENTORY_FILE']).get_hosts('all')


def test_hosts_file(host):
    f = host.file('/etc/hosts')

    assert f.exists
    assert f.user == 'root'
    assert f.group == 'root'


def test_borg_installed(host):
    borg = host.package('borgbackup')

    assert borg.is_installed


def test_borg_server_layout(host):
    backup = host.user('backup')

    assert backup.exists
    assert host.file('/home/backup/repos/client1').is_directory
    assert host.file('/home/backup/repos/client2').is_directory
    assert host.file('/home/backup/.ssh/authorized_keys').exists


def test_authorized_keys_restricted(host):
    keys = host.file('/home/backup/.ssh/authorized_keys').content_string

    assert 'borg serve --append-only --restrict-to-path /home/backup/repos/client1' in keys
    assert '--restrict-to-path /home/backup/repos/client2' in keys
    assert 'append-only --restrict-to-path /home/backup/repos/client2' not in keys
